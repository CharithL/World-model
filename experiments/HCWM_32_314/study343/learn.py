"""HCWM 3.43. Frozen copy-task estimates, late offers, exact parity evaluation."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from study341.experiment import (SEEDS, TRAIN, PRICE, CODES, features, train, physical,
                                 test, decide_tests, manifest)
from study342.transfer import combine, readout, KNOWN
from study343.bound import OFFERS, STAGE

PRICES = np.array([float(c) for i,c in OFFERS])
OFFERED = np.array([i+1 for i,c in OFFERS])
HERE = Path(__file__).resolve().parent
SWAP = [0,2,1]
STREAM = 3430000


def mirror(x):
    return x[:, [0,2,1,3]][:,:,SWAP,:]


def gains(pred):
    # one-bit copy success is used on its native scale, with no parity feedback
    both = pred[:,3]
    return both[:,OFFERED] - both[:,[0]] - PRICES


def decode(base,axis,scalar):
    return (gains(readout(base,axis,scalar))>0).astype(np.int8)


def decision(pred,prob):
    diff = gains(pred)
    gross = pred[:,3,0] + np.maximum(diff,0).mean(axis=1)
    return int((prob@gross-PRICE).argmax()),(diff>0).astype(np.int8)


def bins(counts, size, fixed=False):
    # Encode a test outcome into contiguous groups fitted from observed successes.
    # Skip is an alternative to buying either port, except in the fixed-code audit
    # where the same skip is also available.
    best = None
    for port in range(3):
        ids = np.flatnonzero(CODES==port)
        total = int(counts[ids].sum())
        cuts = [()] if port==0 else ([(1,2)] if fixed else combinations(range(1,9),size-1))
        for cut in cuts:
            util = -PRICE[port]
            actions = np.zeros((19,4),np.int8)
            msg = np.full(19,-1,np.int8)
            pooled = np.full((size,3),np.nan)
            for g,group in enumerate(np.split(ids,list(cut))):
                n = counts[group,:3].sum(axis=0)
                pay = (n[...,1]+.5)/(n.sum(-1)+1.)
                pred = combine(pay[None])
                d = gains(pred)[0]
                msg[group] = g
                pooled[g] = pred[0,3]
                actions[group] = d>0
                util += n.sum()/total*(pred[0,3,0]+np.maximum(d,0).mean())
            if best is None or util>best[0]:
                best = (util,port,actions,msg,pooled)
    _,port,actions,msg,pooled = best
    return (port,actions),dict(code=msg,prediction=pooled)


def law(diag,side,alias=False):
    mass,reward = physical(diag,alias,bits=3)
    # The matched relabeling changes which isolated channel is observed.
    if side:
        mass = mass[::-1].copy()
    val = reward[:,3,:]
    net = np.stack((np.broadcast_to(val[:,[0]],(2,4)),val[:,OFFERED]-PRICES),axis=-1)
    for port in range(3):
        np.testing.assert_allclose(mass[:,CODES==port].sum(axis=1),1.,atol=1e-14,rtol=0)
    if alias:
        np.testing.assert_array_equal(mass[0],mass[1])
    return mass,net


def ideal(laws,diag):
    mass,net = laws
    full = np.einsum('fk,fqa->kqa',mass/2,net)
    act = full.argmax(-1)
    # Exact stage determined the best two-message partition: 0 and 1 vs 2-8.
    bit = np.zeros_like(act)
    idx = np.flatnonzero(CODES==diag)
    for part in (idx[:2],idx[2:]):
        bit[part] = full[part].sum(0).argmax(-1)
    return {'ideal':(diag,act),'ideal_bit':(diag,bit),'skip':(0,act)}


def evaluate(laws,port,actions):
    mass,net = laws
    ids = np.flatnonzero(CODES==port)
    # Each fault and offer gets an exact conditional expected net and purchase rate.
    buy = mass[:,ids]@actions[ids]
    score = net[...,0]+buy*(net[...,1]-net[...,0])-PRICE[port]
    return score,buy


def fit(counts):
    prob,base,axis,z,direct = features(counts,KNOWN)
    pred = readout(base,axis,z)
    chosen,actions = decision(pred,prob)
    np.testing.assert_array_equal(actions,decode(base,axis,z))
    # With the offer visible before compression, save a separate action bit
    # for the given query. Check the four early encoders against the late decoder.
    early = np.empty_like(actions)
    for q in range(4):
        y = readout(base,axis,z)[:,3]
        bit = (y[:,OFFERED[q]]-y[:,0]-PRICES[q]>0).astype(np.uint8)
        early[:,q] = np.array([0,1])[bit]
    np.testing.assert_array_equal(early,actions)
    changed = z.copy()
    for j in (1,2):
        a,b = np.flatnonzero(CODES==j)[:2]
        changed[b] = z[a]
    alt = decode(base,axis,changed)
    expected = actions.copy()
    expected[[2,11]] = actions[[1,10]]
    np.testing.assert_array_equal(alt,expected)
    methods = dict(intact=(chosen,actions),early=(chosen,early),
                   collapse=(chosen,alt),clamp=(chosen,decode(base,axis,np.zeros_like(z))),
                   alias=(chosen,actions),direct=decision(combine(direct),prob))
    pars = dict(probability=prob,base=base,axis=axis,state=z,empirical=direct)
    for label,n in [('binary',2),('ternary',3),('fixed_three',3)]:
        methods[label],extra = bins(counts,n,label=='fixed_three')
        pars.update({label+'_'+k:v for k,v in extra.items()})
    return methods,pars


def main(out):
    out.mkdir(exist_ok=False)
    gate = pd.read_csv(HERE/'bounds/gate.csv')
    assert gate.passed.all() and len(gate)==2
    threshold = gate.half_gap.iloc[0]
    rows,params,tables,cells = [],[],[],[]
    for seed in range(SEEDS):
        diag = 1+seed%2
        data = train(seed,diag,allowed=KNOWN,stream=STREAM)
        assert data.sum()==TRAIN and not data[:,3].any()
        assert np.array_equal(data,mirror(mirror(data)))
        tables.append(data)
        for side,counts in enumerate((data,mirror(data))):
            laws = law(diag,side)
            aliased = law(diag,side,True)
            methods,pars = fit(counts)
            methods.update(ideal(laws,diag))
            methods['forced'] = (diag,methods['intact'][1])
            methods['port_oracle'] = (methods['intact'][0],methods['ideal'][1])
            idx = np.flatnonzero(CODES==diag)
            optimal = methods['ideal'][1][idx]
            assert len(np.unique(optimal,axis=0))==3
            for label,(port,actions) in methods.items():
                score,buy = evaluate(aliased if label=='alias' else laws,port,actions)
                pars[label+'_port'] = port
                pars[label+'_actions'] = actions.astype(np.int8)
                exact = port==diag and np.array_equal(actions[idx[:3]],optimal[:3])
                rows.append((seed,STAGE[side],label,port,int(port==diag),int(port==0),
                             score.mean(),buy.mean(),int(exact)))
                cells.append(np.stack((score,buy)))
            params.append(pars)
    df = pd.DataFrame(rows,columns=['seed','side','method','port','selective','skipped',
                                    'net','protected','three_correct'])
    n = len(methods)
    assert len(df)==SEEDS*2*n and df.net.between(0,1).all()
    cube = np.stack(cells).reshape(SEEDS,2,n,2,2,4)
    # Mirror swaps both location and offer. Reverse the offers in blocks of two.
    np.testing.assert_allclose(cube[:,0],np.take(cube[:,1,:,:,::-1,:],[2,3,0,1],axis=-1),
                               rtol=0,atol=1e-12)
    np.savez_compressed(out/'training.npz',counts=np.stack(tables),seeds=STREAM+np.arange(SEEDS))
    np.savez_compressed(out/'parameters.npz',**{k:np.stack([x[k] for x in params]).reshape(
        SEEDS,2,*np.shape(params[0][k])) for k in params[0]})
    np.savez_compressed(out/'outcomes.npz',cells=cube,methods=np.array(list(methods)),
                        offers=OFFERED-1,fees=PRICES,stages=np.array(STAGE))
    df.to_csv(out/'pairs.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    agg = ['net','protected','skipped','selective','three_correct']
    seeds = df.groupby(['seed','method'])[agg].mean()
    seeds.to_csv(out/'seeds.csv.gz',compression={'method':'gzip','mtime':0})
    report = seeds.groupby('method').mean()
    report.to_csv(out/'summary.csv')
    print(report.to_string())
    net = seeds.net.unstack()
    for method,column in [('ideal','full'),('ideal_bit','best_one_bit'),('skip','skip')]:
        np.testing.assert_allclose(net[method],gate[column].iloc[0],rtol=0,atol=1.e-12)
    np.testing.assert_allclose(net.early,net.intact,atol=1e-12,rtol=0)
    assert (net.intact<=net.ideal+1e-12).all() and (net.binary<=net.ideal_bit+1e-12).all()
    assert (net.alias<=net.skip+1e-12).all()
    signature = seeds.three_correct.unstack()['intact']
    p = test('intact_over_exact_bit',net.intact-net.ideal_bit,threshold)
    other = [test('intact_over_skip',net.intact-net.skip,0),
             test('intact_over_alias',net.intact-net.alias,0),
             test('intact_over_collapse',net.intact-net.collapse,threshold),
             test('three_signatures',signature,.75)]
    other.extend(test('intact_over_'+m,net.intact-net[m],0)
                 for m in ['binary','ternary','direct'])
    decide_tests(p,other,out)
    manifest(out)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
