"""Causal readout test on a previously unseen combination of components."""
from pathlib import Path
import sys
import numpy as np
from study341.experiment import (FEE,PRICE,SEEDS,CODES,features,train,physical,oracle,
                                 test,decide_tests,manifest)
from study341b.order import record,table,late

KNOWN = (0,1,2)


def combine(x):
    # Utility is estimated separately from protection costs.
    new = x[:,1]+x[:,2]-x[:,0]
    return np.concatenate((x,new[:,None]),axis=1).clip(0,1)


def readout(base,axis,z):
    return combine(base+z[:,None,None]*axis)


def one_bit(data):
    # Each port learns just one threshold on mismatch count. Use only observed
    # frequencies and consequences. Apply the same extrapolation as the learner.
    best = None
    counts = data[:,list(KNOWN)]
    for j in range(3):
        records = np.where(CODES==j)[0]
        for cut in ([1] if j==0 else range(1,9)):
            parts = (records[:cut],records[cut:])
            utility = 0.
            act = np.zeros((19,4),dtype=int)
            for group in parts:
                if len(group):
                    freq = counts[group].sum(0)
                    pay = (freq[...,1]+.5)/(freq.sum(-1)+1.)
                    scores = combine(pay[None])[0]-FEE
                    act[group] = scores.argmax(-1)
                    utility += freq.sum()/counts[records].sum()*scores.max(1).mean()
            utility -= PRICE[j]
            if best is None or utility>best[0]:
                best = (utility,j,cut,act)
    value,j,cut,act = best
    return np.full(4,j),act,cut


def transplant(law,port,base,axis,z,mode):
    # Integrate over independent donor records at the recipient's purchased port.
    # Only the scalar travels. The donor contributes no route or terminal outcome.
    mass,r = law
    j = int(port[0])
    assert (port==j).all()
    ids = np.flatnonzero(CODES==j)
    actions = (readout(base,axis,z)-FEE).argmax(-1)
    donor = mass.copy()
    for f in (0,1):
        pair = np.outer(mass[f,ids],mass[f^(mode=='opposite'),ids])
        np.testing.assert_allclose(pair.sum(1),mass[f,ids])
        donor[f,ids] = pair.sum(0)
        for i in ids:
            for k in ids:
                state = z.copy()
                state[i] = z[k]
                predicted = (readout(base,axis,state)[i]-FEE).argmax(-1)
                assert np.array_equal(predicted,actions[k])
    return (donor,r),actions


def opportunity(out):
    rows = []
    for alias in (False,True):
        law = physical(1,alias,bits=3)
        _,actions,v = oracle(*law)
        cho = np.full(4,v.mean(1).argmax())
        for label,port in [('late',cho),('skip',np.zeros(4,int))]:
            record(rows,int(alias),label,law,port,actions,1)
        if alias:
            assert cho[0]==0
        else:
            gap = v[cho[0],3]-v[0,3]
            assert cho[0]==1 and gap>.05 and (v.mean(1).max()-v[0].mean())>.01
            threshold = gap/2
    both = table(rows).rename(columns={'seed':'alias'})
    both.to_csv(out/'ideal.csv',index=False)
    primary = both[(both.method=='late')&(both.alias==0)&(both.route=='both')]
    assert len(primary)==2 and primary.correct.min()>.75
    (out/'threshold.txt').write_text(f'{threshold:.17g}\n')
    return threshold


def run(out):
    out.mkdir(exist_ok=False)
    threshold = opportunity(out)
    rows,counts,params = [],[],[]
    for seed in range(SEEDS):
        diag = 1+seed%2
        data = train(seed,diag,allowed=KNOWN,stream=3420000)
        assert not data[:,3].any()
        counts.append(data)
        prob,base,axis,z,direct = features(data,KNOWN)
        pred = readout(base,axis,z)
        port,act = late(pred,prob)
        law = physical(diag,bits=3)
        _,ideal,v = oracle(*law)
        q,a,cut = one_bit(data)
        params.append((prob,base,axis,z,port,act,q[0],cut,a))
        zero = (readout(base,axis,np.zeros_like(z))-FEE).argmax(-1)
        # Replay on an observer that can use the measured count but never chooses it.
        observer = (combine(base+np.multiply.outer(z,axis))-FEE).argmax(-1)
        assert np.array_equal(observer,act)
        methods = {'intact':(port,act),'direct':late(combine(direct),prob),
                   'one_bit':(q,a),'clamped':(port,zero),'alias':(port,act),
                   'observer':(port,observer),'ideal_skip':(np.zeros(4,int),ideal),
                   'ideal':(np.full(4,v.mean(1).argmax()),ideal)}
        for tag,(buy,action) in methods.items():
            trial = physical(diag,True,bits=3) if tag=='alias' else law
            record(rows,seed,tag,trial,buy,action,diag)
        for tag in ('same','opposite'):
            donor,read = transplant(law,port,base,axis,z,tag)
            record(rows,seed,tag,donor,port,read,diag)
    np.savez_compressed(out/'training.npz',counts=np.stack(counts))
    np.savez_compressed(out/'parameters.npz',**{k:np.stack(v) for k,v in zip(
        ('prob','base','axis','state','port','action','simple_port','cut','simple_action'),zip(*params))})
    df = table(rows)
    for first in range(0,SEEDS,20):
        df[df.seed.between(first,first+19)].to_csv(out/f'pairs{first:02}.csv.gz',
            index=False,compression={'method':'gzip','mtime':0})
    df.groupby(['method','fault','route','shared']).mean().drop(columns='seed').to_csv(out/'cells.csv')
    x = df.groupby(['seed','method'])[['net','correct','buy','diagnostic']].mean()
    x.groupby('method').mean().to_csv(out/'all_routes.csv')
    new = df[df.route=='both']
    match = df.set_index(['method','seed','fault','route'])[['net','correct','buy']]
    for control in ['same','observer']:
        np.testing.assert_allclose(match.loc['intact'].sort_index(),match.loc[control].sort_index(),
                                   rtol=0,atol=1.e-12)
    y = new.groupby(['seed','method'])[['net','correct','buy','diagnostic']].mean()
    y.to_csv(out/'seeds.csv')
    y.groupby('method').mean().to_csv(out/'novel_route.csv')
    net = y.net.unstack()
    acc = new.pivot(index='seed',columns=['method','fault'],values='correct')
    primary = test('transfer_over_skip',net.intact-net.ideal_skip,threshold)
    checks = [test(f'target_{f}',acc['intact',f],.75) for f in (0,1)]
    checks += [test('same_over_opposite',net.same-net.opposite,threshold),
               test('intact_over_clamp',net.intact-net.clamped,0),
               test('intact_over_alias',net.intact-net.alias,0),
               test('intact_over_direct',net.intact-net.direct,0),
               test('intact_over_one_bit',net.intact-net.one_bit,0)]
    decide_tests(primary,checks,out)
    manifest(out)


if __name__=='__main__':
    run(Path(sys.argv[1]))
