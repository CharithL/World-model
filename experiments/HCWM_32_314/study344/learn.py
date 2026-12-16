"""Fit from chosen-action outcomes and measure behavior by exact integration."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
import pandas as pd

from study341.experiment import decide_tests, manifest, test as paired_test
from study344.bound import N, FEE, OFFERS, MODES, law, terminal
from study344.inference import calibrate, verify_physics, FIRST

HERE = Path(__file__).resolve().parent
SEEDS = 40
STAGE = np.array([s for s,c in OFFERS])
PRICE = np.array([float(c) for s,c in OFFERS])
K = N+1
CELLS = np.arange(K)
SUBSETS = ((np.arange(1<<K)[:,None]>>CELLS)&1).astype(int)


def test(label,x,margin):
    a = np.asarray(x,float)
    if np.ptp(a)==0.:
        y = float(a[0])
        return dict(test=label,mean=y,margin=margin,low=y,high=y,p=float(y<=margin))
    return paired_test(label,a,margin)


def credit(n):
    return (n[...,1]+.5)/(n.sum(-1)+1.)


def partition_bank():
    df = pd.read_csv(HERE/'bounds/partitions.csv',usecols=['encoding'])
    # Only assignment vectors, never their exact values, enter the search.
    x = np.array([[int(c) for c in v[1:]] for v in df.encoding],dtype=np.int8)
    assert x.shape==(3281,K)
    return x,np.stack([(x==j)@(1<<CELLS) for j in range(3)],axis=1)


def make_actions(p):
    # p is predicted success for no repair, internal repair, external repair.
    return (p[:,1+STAGE]-p[:,[0]]>PRICE).astype(np.int8),(p[:,2]>p[:,1]).astype(np.int8)


def decode(base,axis,z):
    return make_actions((base+np.outer(z,axis)).clip(0,1))


def fit(table,bank):
    freq = table.sum((1,2))
    weight = (freq+1)/(freq.sum()+K)
    pay = credit(table)
    base = weight@pay
    _,_,v = np.linalg.svd((pay-base)*np.sqrt(weight[:,None]),full_matrices=False)
    axis = v[0]*np.sign(v[0,np.argmax(abs(v[0]))])
    z = (pay-base)@axis
    intact = decode(base,axis,z)
    replaced = z.copy()
    replaced[3] = replaced[4]
    alt = decode(base,axis,replaced)
    for before,after in zip(intact,alt):
        check = before.copy()
        check[3] = before[4]
        assert np.array_equal(after,check)
    # Choose the optimal empirical grouping over all at-most-three partitions.
    codes,masks = bank
    sets = (SUBSETS@table.reshape(K,6)).reshape(-1,3,2)
    pooled = credit(sets)
    util = np.maximum(pooled[:,[0]],pooled[:,1+STAGE]-PRICE).mean(1)
    best = (util*sets.sum((1,2)))[masks].sum(1).argmax()
    tri = codes[best]
    p3 = pooled[masks[best][tri]]
    four = np.array([0,0,1,2,3,3,3,3,3])
    p4 = credit(np.stack([table[four==j].sum(0) for j in range(4)]))[four]
    # Early action code, evaluated separately for each realized offer.
    prediction = (base+np.outer(z,axis)).clip(0,1)
    bit = np.column_stack([prediction[:,1+s]-prediction[:,0]>float(c) for s,c in OFFERS])
    assert np.array_equal(bit,intact[0])
    methods = dict(intact=intact,early=(bit.astype(np.int8),intact[1]),
                   replacement=alt,clamped=decode(base,axis,np.zeros_like(z)),
                   fitted_three=make_actions(p3),fixed_four=make_actions(p4),
                   direct=make_actions(pay))
    pars = dict(empirical=pay,base=base,axis=axis,state=z,code=tri,tri_pay=p3,four_pay=p4)
    return methods,pars


def laws():
    mass = {mode:np.array([list(map(float,law(mode,f))) for f in range(2)]) for mode in MODES}
    t = np.array([[float(terminal(f,a)) for a in (-1,0,1)] for f in range(2)])
    def ideal(code):
        p = np.zeros_like(mass['cached'].T@t)
        for msg in set(code):
            idx = code==msg
            wt = mass['cached'][:,idx].sum(1)
            p[idx] = (wt@t)/wt.sum()
        return make_actions(p)
    exact = pd.read_csv(HERE/'bounds/records.csv')
    tri = exact.message.to_numpy()
    oracle = dict(ideal=ideal(CELLS),ideal_three=ideal(tri))
    for method,name in [('ideal','optimal'),('ideal_three','best_three')]:
        expected = np.array([list(map(int,w[1:])) for w in exact[name]])
        np.testing.assert_array_equal(oracle[method][0],expected)
    return mass,t,oracle


def score(mass,t,policy):
    action,guess = policy
    correct = (mass*(guess[None,:]==np.arange(2)[:,None])).sum(1)
    protection = mass@action
    value = (t[:,[0]] + protection*(t[:,1+STAGE]-PRICE-t[:,[0]]))-float(FEE)
    return correct,value,protection


def main(out,njobs):
    out.mkdir(exist_ok=False)
    partial = out/'partial'
    partial.mkdir()
    gate = pd.read_csv(HERE/'bounds/gate.csv').iloc[0]
    assert bool(gate.passed) and gate.gap>.0002
    checks = verify_physics()
    pd.DataFrame(checks,columns=['w0_sign','w1_sign','w2_sign','fault','mode',
                                'p00','p01','p10','p11']).to_csv(out/'physics.csv',index=False)
    bank = partition_bank()
    mass,t,oracle = laws()
    with ProcessPoolExecutor(max_workers=njobs) as pool:
        list(pool.map(calibrate,[(i,partial) for i in range(SEEDS)]))
    training,params,rows,cells = [],[],[],[]
    for seed in range(SEEDS):
        with np.load(partial/f'{seed:02d}.npz',allow_pickle=False) as saved:
            data = {k:saved[k] for k in saved.files}
        training.append(data)
        methods,pars = fit(data['counts'],bank)
        methods.update(oracle)
        for label,mode in [('fresh','fresh'),('reversed','reversed'),('outsourced','outsourced')]:
            methods[label] = methods['intact']
        for label,policy in methods.items():
            mode = label if label in MODES else 'cached'
            accuracy,net,repairs = score(mass[mode],t,policy)
            correct = np.array_equal(policy[0][1:5],oracle['ideal'][0][1:5])
            rows.append((seed,label,*accuracy,accuracy.mean(),net.mean(),repairs.mean(),int(correct)))
            cells.append(np.stack((net,repairs)))
            pars[label+'_actions'],pars[label+'_diagnosis'] = policy
        params.append(pars)
    observed = np.stack([r['diagnostic_audit'] for r in training]).sum(axis=0)
    proportions = observed/observed.sum(axis=1,keepdims=True)
    pd.DataFrame(dict(k=CELLS,internal=proportions[0],expected_internal=mass['cached'][0],
                      external=proportions[1],expected_external=mass['cached'][1])).to_csv(
        out/'frequencies.csv',index=False)
    def stack(records):
        return {k:np.stack([p[k] for p in records]) for k in records[0]}
    np.savez_compressed(out/'training.npz',seeds=np.arange(SEEDS)+FIRST,**stack(training))
    np.savez_compressed(out/'parameters.npz',**stack(params))
    # Validate the packed calibration arrays before dropping identical temporary files.
    with np.load(out/'training.npz',allow_pickle=False) as saved:
        for key in training[0]:
            np.testing.assert_array_equal(saved[key],np.stack([a[key] for a in training]))
    for seed in range(SEEDS):
        (partial/f'{seed:02d}.npz').unlink()
    partial.rmdir()
    cube = np.stack(cells).reshape(SEEDS,len(methods),2,2,len(OFFERS))
    np.savez_compressed(out/'cells.npz',values=cube,methods=np.array(list(methods)),
                        stage=STAGE,price=PRICE)
    frame = pd.DataFrame(rows,columns=['seed','method','internal','external','accuracy',
                                        'net','protection','four_patterns'])
    assert len(frame)==SEEDS*len(methods) and frame.net.between(0,1).all()
    frame.to_csv(out/'seeds.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    summary = frame.drop(columns='seed').groupby('method').mean()
    summary.to_csv(out/'summary.csv')
    print(summary.to_string())
    a = frame.pivot(index='seed',columns='method',values='accuracy')
    n = frame.pivot(index='seed',columns='method',values='net')
    main = frame[frame.method=='intact'].sort_values('seed')
    def equal(x,y):
        np.testing.assert_allclose(x,y,rtol=0,atol=1e-12)
    equal(n.ideal,gate.full)
    equal(n.ideal_three,gate.three)
    equal(a.ideal,gate.accuracy)
    equal(a.fresh,.5)
    equal(a.reversed+a.intact,1.)
    for same in ['early','outsourced']:
        equal(cube[:,list(methods).index('intact')],cube[:,list(methods).index(same)])
        equal(a.intact,a[same])
    assert (n.fitted_three<=gate.three+1.e-12).all()
    assert (n.to_numpy()<=gate.full+1.e-12).all()
    assert (a.intact<=gate.accuracy+1.e-12).all()
    assert (n.fresh<=gate.skip-float(FEE)+1.e-12).all()
    primary = test('cached_localization',a.intact,.70)
    others = [test('internal',main.internal,.65),test('external',main.external,.65),
              test('intact_over_fresh',n.intact-n.fresh,0.),
              test('intact_over_exact_three',n.intact-n.ideal_three,gate.margin),
              test('intact_over_substitution',n.intact-n.replacement,gate.margin),
              test('four_patterns',main.four_patterns,.70),
              test('intact_over_fitted_three',n.intact-n.fitted_three,0.),
              test('intact_over_direct',n.intact-n.direct,0.)]
    decide_tests(primary,others,out)
    manifest(out)


if __name__=='__main__':
    main(Path(sys.argv[1]),int(sys.argv[2]))
