"""Pair every comparison within an independently trained individual."""
from pathlib import Path
import sys
import zipfile
import numpy as np
import pandas as pd
from scipy.stats import t
from .world import SEEDS,COSTS


def contrasts(df):
    table = df.groupby(['seed','method']).mean(numeric_only=True).unstack()
    a = table['net']
    c = {f'over_{key}':a.active-a[key] for key in a if key!='active'}
    c['forecast_brier_gain'] = table['constant_brier'].active-table['prior_brier'].active
    c['ideal_over_skip'] = a.ideal-a.skip
    c['ideal_over_active'] = a.ideal-a.active
    active = df[df.method=='active']
    def impact(field,cause):
        data = active.groupby(['seed',cause])[field].mean().unstack()
        return data.iloc[:,1]-data.iloc[:,0]
    c['more_checks_low_cost'] = -impact('check','cost')
    for cause in ['body','memory','sensor']:
        for label in ['move','rest','check','prior_forecast','before']:
            c[cause+'_'+label] = impact(label,cause)
    c['specificity'] = (c['memory_rest']-c['memory_move'])+(c['body_move']-c['body_rest'])
    return pd.DataFrame(c)


def stats(a):
    x = np.asarray(a)
    assert len(x)==SEEDS and np.isfinite(x).all()
    mu = x.mean()
    se = x.std(ddof=1)/np.sqrt(SEEDS)
    boot = np.random.default_rng(5160000).integers(SEEDS,size=(10000,SEEDS))
    lo,hi = np.quantile(x[boot].mean(1),[.025,.975])
    return dict(mean=mu,se=se,low=mu-t.ppf(.975,SEEDS-1)*se,high=mu+t.ppf(.975,SEEDS-1)*se,
                boot_low=lo,boot_high=hi,positive=int((x>0).sum()))


def tests(c):
    spec = [('over_yoked',.05),('over_random',0.),('over_direct',0.),('over_conflict',0.),
            ('specificity',0.),('forecast_brier_gain',0.)]
    rows = []
    for k,delta in spec:
        s = stats(c[k])
        p = t.sf((s['mean']-delta)/s['se'],SEEDS-1) if s['se'] else float(s['mean']<=delta)
        rows.append(dict(contrast=k,**s,threshold=delta,p=p))
    rows[0]['adjusted'] = rows[0]['p']
    prev = 0.
    for i,row in enumerate(sorted(rows[1:],key=lambda x:x['p'])):
        prev = max(prev,min(1.,(len(rows)-1-i)*row['p']))
        row['adjusted'] = prev
    for row in rows:
        row['crossed'] = row['adjusted']<=.05
        row['confirmatory_pass'] = rows[0]['crossed'] and row['crossed']
    return pd.DataFrame(rows)


def pack(folder,name,files):
    path = folder/name
    with zipfile.ZipFile(path,'x') as z:
        for f in files:
            z.writestr(zipfile.ZipInfo(f.name),f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(path) as z:
        for f in files:
            assert z.read(f.name)==f.read_bytes()
    for f in files:
        f.unlink()


def summarize(out):
    def read(name):
        return pd.concat([pd.read_csv(out/f'{name}{i:02}.csv') for i in range(SEEDS)],ignore_index=True)
    df,matched = read('arm'),read('fault')
    assert len(df)==SEEDS*8*2*12 and len(matched)==SEEDS*8*3
    metrics = list(df.columns)[8:]
    for name,index in [('means',['method']),('panels',['body','memory','sensor','cost','method']),
                       ('individual',['seed','method']),('costs',['cost','method'])]:
        df.groupby(index)[metrics].mean().to_csv(out/f'{name}.csv')
    matched.groupby('flips').mean(numeric_only=True).drop(columns=['seed','body','sensor','cost']).to_csv(out/'memory.csv')
    c = contrasts(df)
    assert (c.over_copy==0).all()
    c.to_csv(out/'paired.csv')
    pd.DataFrame([dict(contrast=k,**stats(c[k])) for k in c]).to_csv(out/'intervals.csv',index=False)
    test = tests(c)
    test.to_csv(out/'criteria.csv',index=False)
    state = 'primary passed' if test.confirmatory_pass.iloc[0] else 'primary missed'
    with open(out/'decision.txt','w') as f:
        print(state,file=f)
        print('all six tests passed',bool(test.confirmatory_pass.all()),file=f)
        print('independent Level 9 unverified',file=f)
    learning = []
    for seed in range(SEEDS):
        with np.load(out/f'model{seed:02}.npz') as weights:
            for label in ['learning','passive_learning']:
                learning.extend([[seed,label,*row] for row in weights[label]])
    pd.DataFrame(learning,columns=['seed','agent','epoch','probe_rate','observation_brier',
                                  'reward_brier','reward']).to_csv(out/'training.csv',index=False)
    for i in range(0,SEEDS,10):
        files = [out/f'{k}{s:02}.{ext}' for s in range(i,i+10) for k,ext in
                 [('model','npz'),('arm','csv'),('fault','csv')]]
        pack(out,f'seeds{i:02}-{i+9:02}.zip',files)


if __name__=='__main__':
    summarize(Path(sys.argv[1]))
