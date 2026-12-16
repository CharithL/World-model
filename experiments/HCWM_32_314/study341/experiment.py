"""Learn a paid test and an outcome representation without fault targets."""
from pathlib import Path
import hashlib
import sys
import numpy as np
import pandas as pd
from scipy.stats import binom,t
from study337.world import BASE

L,H = BASE
TRAIN,SEEDS = 131072,40
FEE = np.array([0.,.05,.05])
PRICE = np.array([0.,.025,.025])
MASKS = np.array([[0,0],[1,0],[0,1],[1,1]])  # reuse of memory, relay
ROUTES = ['neither','memory','relay','both']
BITS = 8
CODES = np.array([0]+[j for j in (1,2) for _ in range(BITS+1)])


def remember(signal,write_error):
    # Delayed output must be computed from the register. The source is discarded.
    register = signal ^ write_error
    del signal
    return register


def train(seed,diagnostic,allowed=(0,1,2,3),stream=3410000):
    rng = np.random.default_rng(stream+seed)
    n = TRAIN
    # The hidden variables are confined to generating the physical observations.
    fault = rng.integers(2,size=n)
    m,e = np.where(fault==0,H,L),np.where(fault==1,H,L)
    route = rng.choice(allowed,n)
    port = rng.integers(3,size=n)
    act = rng.integers(3,size=n)
    ref = rng.integers(2,size=(n,BITS),dtype=np.int8).astype(bool)
    passed = ref^(rng.random(ref.shape)<e[:,None])
    input_bits = np.where((port==diagnostic)[:,None],ref,passed)
    obs = remember(input_bits,rng.random(ref.shape)<m[:,None])
    k = (obs!=ref).sum(1)
    code = np.where(port==0,0,1+(port-1)*9+k)
    # Task A. Copy one unknown bit after transmission and delayed retrieval.
    rm = np.where((MASKS[route,0]==1)&(act!=1),m,L)
    re = np.where((MASKS[route,1]==1)&(act!=2),e,L)
    target = rng.random(n)<.5
    relay = target^(rng.random(n)<re)
    recall = remember(relay,rng.random(n)<rm)
    y = (recall==target).astype(int)
    # Only experienced code, route, action and binary consequence survive.
    idx = ((code*4+route)*3+act)*2+y
    table = np.bincount(idx,minlength=19*4*3*2).reshape(19,4,3,2)
    assert table.sum()==n
    return table.astype(np.int32)


def features(table,allowed=(0,1,2,3)):
    # One scalar describing shared changes in success across actions and routes.
    # The weighted SVD has no access to location, port meaning or the physical law.
    data = table[:,list(allowed)]
    n = data.sum(-1)
    empirical = (data[...,1]+.5)/(n+1.)
    freq = n.sum((1,2)).astype(float)
    wt = (freq+1.)/(freq.sum()+len(freq))
    base = np.einsum('c,cra->ra',wt,empirical)
    centered = (empirical-base).reshape(len(freq),-1)
    _,_,vh = np.linalg.svd(centered*np.sqrt(wt[:,None]),full_matrices=False)
    axis = vh[0]
    axis = axis*np.sign(axis[np.argmax(np.abs(axis))])
    z = centered@axis
    prob = np.zeros((3,19))
    for port in range(3):
        ids = CODES==port
        prob[port,ids] = (freq[ids]+1.)/(freq[ids].sum()+ids.sum())
    return prob,base,axis.reshape(base.shape),z,empirical


def decide(pred,prob):
    utility = pred-FEE
    planned = prob@utility.max(-1)-PRICE[:,None]
    return planned.argmax(0),utility.argmax(-1)


def physical(diagnostic,alias=False,bits=2):
    # Exact expectation for every possible observation. Columns are possible
    # records for each chosen port, selected before the record is available.
    mass = np.zeros((2,19))
    mass[:,0] = 1
    reward = np.empty((2,4,3))
    for f in (0,1):
        m,e = (H,L) if f==0 else (L,H)
        q = m+e-2*m*e
        for j in (1,2):
            p = m if j==diagnostic and not alias else q
            mass[f,CODES==j] = binom.pmf(np.arange(9),8,p)
        for route,(sm,se) in enumerate(MASKS):
            for act in range(3):
                a = m if sm and act!=1 else L
                b = e if se and act!=2 else L
                # Match the parity of the original bits from their stored copies.
                reward[f,route,act] = (1+((1-2*a)*(1-2*b))**bits)/2
    for j in range(3):
        np.testing.assert_allclose(mass[:,CODES==j].sum(1),1.)
        if j!=diagnostic or alias:
            np.testing.assert_array_equal(mass[0,CODES==j],mass[1,CODES==j])
    return mass,reward


def oracle(mass,reward):
    joint = np.einsum('fc,fra->cra',mass,reward-FEE)/2
    gross = joint.max(-1)
    v = np.array([gross[CODES==j].sum(0) for j in range(3)])-PRICE[:,None]
    assert np.allclose(v[1:,0],v[0,0]-PRICE[1:])
    return v.argmax(0),joint.argmax(-1),v


def audit(out):
    rows = []
    for alias in (False,True):
        for bits in (1,2):
            mass,r = physical(1,alias,bits)
            _,_,v = oracle(mass,r)
            for i,route in enumerate(ROUTES):
                rows.append((alias,bits,route,*v[:,i],v[:,i].max()-v[0,i]))
            gap = (v.max(0)-v[0]).mean()
            if alias:
                assert abs(gap)<1.e-12
            else:
                assert gap>.01
                if bits==2:
                    threshold = gap/2
    pd.DataFrame(rows,columns=['alias','bits','route','skip','memory_test','repeat','gap']).to_csv(
        out/'opportunity.csv',index=False)
    (out/'threshold.txt').write_text(f'{threshold:.17g}\n')
    return threshold


def evaluate(mass,reward,port,act):
    rows = []
    for f in (0,1):
        for i,route in enumerate(ROUTES):
            a = act[:,i]
            w = mass[f]*(CODES==port[i])
            assert abs(w.sum()-1)<1.e-12
            correct = f+1 if MASKS[i,f] else 0
            paid = w@(reward[f,i,a]-FEE[a])-PRICE[port[i]]
            rows.append((f,route,MASKS[i,f],paid,w@(a==correct),int(port[i]!=0),
                         w@(a==1),w@(a==2)))
    return rows


def test(name,x,margin):
    x = np.asarray(x)
    mean = x.mean()
    se = x.std(ddof=1)/np.sqrt(len(x))
    dist = t.ppf(.975,len(x)-1)*se
    p = float(t.sf((mean-margin)/se,len(x)-1)) if se>0 else float(mean<=margin)
    return dict(test=name,mean=mean,margin=margin,low=mean-dist,high=mean+dist,p=p)


def decide_tests(primary,secondary,out):
    ordered = sorted(secondary,key=lambda x:x['p'])
    primary['adjusted'] = primary['p']
    primary['passed'] = primary['p']<.05
    prev = 0.
    for j,row in enumerate(ordered):
        prev = max(prev,min(1.,(len(ordered)-j)*row['p']))
        row['adjusted'] = prev
        row['passed'] = primary['passed'] and prev<.05
    frame = pd.DataFrame([primary]+secondary)
    frame.to_csv(out/'criteria.csv',index=False)
    print(frame.to_string(index=False))


def manifest(out):
    with (out/'outputs.sha256').open('w') as file:
        for p in sorted(out.iterdir()):
            if p.name!='outputs.sha256':
                print(hashlib.sha256(p.read_bytes()).hexdigest(),p.name,sep='  ',file=file)


def run(out):
    out.mkdir(exist_ok=False)
    threshold = audit(out)
    tables,rows,latent = [],[],[]
    params = []
    for seed in range(SEEDS):
        diag = 1+seed%2
        table = train(seed,diag)
        tables.append(table)
        prob,base,axis,z,direct = features(table)
        pred = np.clip(base+z[:,None,None]*axis,0,1)
        choice,act = decide(pred,prob)
        params.append((prob,base,axis,choice,act))
        # A passive observer of the same record receives no additional training.
        replay = (base+z[:,None,None]*axis).clip(0,1)
        assert np.array_equal((replay-FEE).argmax(-1),act)
        latent.append(z)
        mass,r = physical(diag)
        port,optimal,_ = oracle(mass,r)
        common = np.zeros(4,int)
        passive = np.broadcast_to(act[:1],act.shape)
        anon = (pred.mean(axis=1)-FEE).argmax(-1)
        methods = {'learner':(choice,act),'skip':(common,passive),
                   'direct':decide(direct,prob),'ideal':(port,optimal),
                   'no_route':(choice,np.repeat(anon[:,None],4,axis=1)),
                   'observer':(choice,(replay-FEE).argmax(-1)),
                   'alias':(choice,act),'ideal_skip':(common,optimal)}
        for tag,(buy,actions) in methods.items():
            dist = physical(diag,True)[0] if tag=='alias' else mass
            for row in evaluate(dist,r,buy,actions):
                rows.append((seed,tag,*row,int(buy[ROUTES.index(row[1])]==diag)))
    # Counts and the deterministic fit recipe fully specify each fitted controller.
    np.savez_compressed(out/"parameters.npz",**{key:np.stack(vals) for key,vals in zip(
        ("prob","base","axis","choice","action"),zip(*params))})
    np.savez_compressed(out/'training.npz',counts=np.stack(tables),state=np.stack(latent))
    df = pd.DataFrame(rows,columns=['seed','method','fault','route','shared','net',
                                  'correct','buy','protect_memory','protect_relay','diagnostic'])
    by = df.groupby(['seed','method'])[['net','correct','buy','diagnostic']].mean()
    by.to_csv(out/'seeds.csv')
    df.groupby(['method','fault','route','shared']).mean().drop(columns='seed').to_csv(out/'cells.csv')
    df.groupby('method').mean(numeric_only=True)[['net','correct','buy','diagnostic']].to_csv(out/'means.csv')
    for start in range(0,SEEDS,10):
        df[df.seed.between(start,start+9)].to_csv(out/f'pairs{start:02}.csv.gz',index=False,
                    compression={'method':'gzip','mtime':0})
    v = by.net.unstack()
    np.testing.assert_array_equal(v.learner,v.observer)
    assert np.all(v.learner<=v.ideal+1.e-12)
    sub = df[df.method=='learner'].groupby(['seed','fault','shared']).correct.mean().unstack([1,2])
    primary = test('net_over_ideal_skip',v.learner-v.ideal_skip,threshold)
    tests = [test(f'correct_{f}_{s}',sub[f,s],.75) for f in (0,1) for s in (0,1)]
    tests += [test('net_over_alias',v.learner-v.alias,0),
              test('net_over_direct',v.learner-v.direct,0),
              test('net_over_no_route',v.learner-v.no_route,0)]
    decide_tests(primary,tests,out)
    manifest(out)


if __name__=='__main__':
    run(Path(sys.argv[1]))
