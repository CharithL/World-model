"""Seed-level comparisons, controlling secondary familywise error."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import t
from study333.report import pack
from .design import SEEDS,PANELS,PERIODS
from .chart import plot

BOOT = np.random.default_rng(5630000).integers(SEEDS,size=(10000,SEEDS))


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
    specs = [("over_fixed_mix",threshold,False),("over_frozen",0.,False),
             ("less_waste",.30,False),("find_b",.50,False),("resume_a",.50,False),
             ("over_swap",0.,False),("original_over_frozen",0.,False),
             ("transfer_over_fixed_mix",0.,False),("over_direct",0.,False),
             ("over_count",0.,False),("null_over_never",.005,True)]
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


def contrasts(arms,stages):
    wide = arms.set_index(['seed','panel','method']).net.unstack()
    c = {}
    for name in PANELS:
        b = wide.xs(name,level='panel')
        assert np.array_equal(b.adaptive,b.passive)
        prefix = '' if name=='matched' else name+'_'
        for k in b:
            if k not in ('adaptive','passive'):
                c[prefix+'over_'+k] = b.adaptive-b[k]
    m = stages[(stages.panel=='matched')&(stages.method=='adaptive')]
    def period(p,t):
        return m[(m.period==p)&(m.part==t)].set_index('seed')
    c.update(less_waste=period('outage','early').check-period('outage','late').check,
             find_b=period('alternative','late').port_b,
             resume_a=period('restored','late').port_a,
             off_late=period('outage','late').check,
             off_early=period('outage','early').check)
    return pd.DataFrame(c)


def report(out):
    keys = ['arms','stages','curve','delay']
    def read(key):
        return pd.concat([pd.read_csv(out/f'{key}{i:02}.csv',keep_default_na=False) for i in range(SEEDS)],ignore_index=True)
    arms,stages,curve,delay = [read(k) for k in keys]
    assert [len(z) for z in (arms,stages,curve,delay)]==[SEEDS*n for n in (45,480,64,4)]
    for df,cols,name in [(arms,['panel','method'],'panels'),
                         (stages,['panel','period','part','method'],'stages'),
                         (curve,['period','end'],'trajectory')]:
        df.drop(columns='seed').groupby(cols).mean().to_csv(out/f'{name}.csv')
    plot(curve,out)
    delay.to_csv(out/'lag_by_seed.csv',index=False)
    times = []
    for p in PERIODS:
        x = delay[delay.period==p]
        times.append(dict(period=p,median_bin_end=x.bin_end.median(),q1=x.bin_end.quantile(.25),
                          q3=x.bin_end.quantile(.75),censored=x.censored.sum()))
    pd.DataFrame(times).to_csv(out/'latency.csv',index=False)
    c = contrasts(arms,stages)
    c.to_csv(out/'paired.csv')
    pd.DataFrame([dict(contrast=k,**stats(c[k])) for k in c]).to_csv(out/'intervals.csv',index=False)
    results = tests(c,float(np.loadtxt(out/'threshold.txt')))
    results.to_csv(out/'criteria.csv',index=False)
    with open(out/'decision.txt','w') as f:
        print('primary',bool(results.passed.iloc[0]),file=f)
        print('secondary',int(results.passed.iloc[1:].sum()),'of 10',file=f)
        print('functional statistics',bool(results.passed.iloc[:7].all()),file=f)
        print('new task transfer',bool(results.passed.iloc[7]),file=f)
        print('both comparative tests',bool(results.passed.iloc[8:10].all()),file=f)
        print('null equivalence',bool(results.passed.iloc[10]),file=f)
        print('independent Level 9 unverified',file=f)
    for i in range(0,SEEDS,5):
        group = [out/f'{k}{s:02}.csv' for s in range(i,i+5) for k in keys]
        group.extend(out/f'state{s:02}.npz' for s in range(i,i+5))
        pack(out,f'seeds{i:02}-{i+4:02}.zip',group)


if __name__=='__main__':
    report(Path(sys.argv[1]))
