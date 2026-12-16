"""Inference on paired seed scores, preserving all comparisons and fits."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import t
from study333.report import pack
from .world import SEEDS,COST

BOOT = np.random.default_rng(5550000).integers(SEEDS,size=(10000,SEEDS))


def stats(x):
    a = np.asarray(x)
    assert len(x)==SEEDS and np.isfinite(x).all()
    mean = a.mean()
    se = a.std(ddof=1)/np.sqrt(SEEDS)
    half = t.ppf(.975,SEEDS-1)*se
    lo,hi = np.quantile(a[BOOT].mean(1),[.025,.975])
    return dict(mean=mean,low=mean-half,high=mean+half,se=se,
                boot_low=lo,boot_high=hi,positive=int((a>0).sum()))


def tests(c,threshold):
    specs = [("over_ordinary_only",threshold,False),("over_no_probe",0.,False),
             ("selectivity",.50,False),("swap",0.,False),("transfer_route",0.,False),
             ("over_reassigned",0.,False),("less_when_costly",0.,False),
             ("over_direct",0.,False),("over_tally",0.,False)]
    rows = []
    for key,target,equiv in specs:
        s = stats(c[key])
        d = target-abs(s['mean']) if equiv else s['mean']-target
        p = t.sf(d/s['se'],SEEDS-1) if s['se'] else float(d<=0)
        rows.append(dict(contrast=key,test='equivalence' if equiv else 'gain',margin=target,p=p,**s))
    rows[0]['adjusted'] = rows[0]['p']
    prev = 0.
    for i,r in enumerate(sorted(rows[1:],key=lambda a:a['p'])):
        prev = max(prev,min(1.,(len(rows)-1-i)*r['p']))
        r['adjusted'] = prev
    for r in rows:
        r['crossed'] = r['adjusted']<=.05
        r['passed'] = rows[0]['crossed'] and r['crossed']
    return pd.DataFrame(rows)


def contrasts(arms):
    x = arms[arms.cost==COST].set_index(['seed','panel','method'])
    b = x.xs('base',level='panel').unstack()
    net = b['net']
    c = {'over_'+k:net.active-net[k] for k in net if k!='active'}
    transfer = x.xs("transfer",level="panel").net.unstack()
    active = arms[(arms.panel=="base")&(arms.method=="active")].set_index(["seed","cost"]).check.unstack()
    c.update(selectivity=b["selectivity"].active,swap=b["single"].active-b["single"].swap_state,
             transfer_route=transfer.active-transfer.ordinary_only,less_when_costly=active[0.]-active[.12])
    for name in ("transfer","alias"):
        d = x.xs(name,level="panel").net.unstack()
        for k in ("tally","direct","ordinary_only","ideal"):
            c[name+"_over_"+k] = d.active-d[k]
    return pd.DataFrame(c)


def report(out):
    def read(key):
        return pd.concat([pd.read_csv(out/f'{key}{i:02}.csv') for i in range(SEEDS)],ignore_index=True)
    arms,cells = read('arms'),read('cells')
    assert len(arms)==SEEDS*90 and len(cells)==SEEDS*120
    for frame,cols,key in [(arms,['panel','cost','method'],'panels'),
                           (cells,['panel','cost','method','storage','sensor'],'conditions')]:
        frame.drop(columns='seed').groupby(cols).mean(numeric_only=True).to_csv(out/f'{key}.csv')
    c = contrasts(arms)
    c.to_csv(out/'paired.csv')
    pd.DataFrame([dict(contrast=k,**stats(c[k])) for k in c]).to_csv(out/'intervals.csv',index=False)
    results = tests(c,float(np.loadtxt(out/'threshold.txt')))
    results.to_csv(out/'criteria.csv',index=False)
    with open(out/'decision.txt','w') as f:
        print('primary passed',bool(results.passed.iloc[0]),file=f)
        print('confirmed secondary tests',int(results.passed.iloc[1:].sum()),'of 8',file=f)
        print('functional criteria',bool(results.passed.iloc[:7].all()),file=f)
        print('both comparative criteria',bool(results.passed.iloc[-2:].all()),file=f)
        print('alias matched selectivity zero by construction',file=f)
        print('independent Level 9 unverified',file=f)
    for i in range(0,SEEDS,5):
        group = [out/f'{k}{s:02}.csv' for s in range(i,i+5) for k in ('arms','cells')]
        group.extend(out/f'model{s:02}.npz' for s in range(i,i+5))
        pack(out,f'seeds{i:02}-{i+4:02}.zip',group)


if __name__=='__main__':
    report(Path(sys.argv[1]))
