"""Seed-paired inference and deterministic archives for HCWM 3.34."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import t
from study333.report import pack
from .model import SEEDS,PRIMARY

INDEX = np.random.default_rng(5260000).integers(SEEDS,size=(10000,SEEDS))


def stats(x):
    a = np.asarray(x)
    assert len(a)==SEEDS and np.isfinite(a).all()
    mean = a.mean()
    se = a.std(ddof=1)/np.sqrt(SEEDS)
    half = t.ppf(.975,SEEDS-1)*se
    lo,hi = np.quantile(a[INDEX].mean(1),[.025,.975])
    return dict(mean=mean,low=mean-half,high=mean+half,se=se,
                boot_low=lo,boot_high=hi,positive=int((a>0).sum()))


def test(c,margin):
    specs = [('over_shuffled',margin,'gain'),('valid_rest',0.,'gain'),('reverse_rest',0.,'drop'),
             ('null_rest',.03,'equivalent'),('shared_error_reduction',0.,'gain'),
             ('no_check_gain',.005,'equivalent'),('over_direct',0.,'gain')]
    rows = []
    for key,target,kind in specs:
        s = stats(c[key])
        d = s['mean']-target
        if kind=='equivalent':
            d = target-abs(s['mean'])
        if kind=='drop':
            d = -d
        p = t.sf(d/s['se'],SEEDS-1) if s['se'] else float(d<=0)
        rows.append(dict(contrast=key,test=kind,margin=target,p=p,**s))
    rows[0]['adjusted'] = rows[0]['p']
    prev = 0.
    for i,r in enumerate(sorted(rows[1:],key=lambda r:r['p'])):
        prev = max(prev,min(1.,(6-i)*r['p']))
        r['adjusted'] = prev
    for r in rows:
        r['crossed'] = r['adjusted']<=.05
        r['passed'] = rows[0]['crossed'] and r['crossed']
    return pd.DataFrame(rows)


def report(out):
    def read(label):
        return pd.concat([pd.read_csv(out/f'{label}{i:02}.csv') for i in range(SEEDS)],ignore_index=True)
    arms,agree,iv,matched,switch,learning = [read(k) for k in
        ('arms','agree','intervene','matched','switch','learning')]
    assert len(arms)==SEEDS*12*15 and len(agree)==SEEDS*12*6 and len(iv)==SEEDS*12*3
    assert len(matched)==SEEDS*45 and len(switch)==SEEDS*15 and len(learning)==SEEDS*20
    def save(df,cols,file):
        df.drop(columns='seed').groupby(cols).mean(numeric_only=True).to_csv(out/file)
    def base(df):
        return df[(df.panel=='base')&(df.price==PRIMARY)]
    save(arms,['panel','price','method'],'panels.csv')
    save(agree,['panel','price','regime','cue'],'agree.csv')
    save(iv,['panel','price','regime'],'intervention.csv')
    save(matched,['group','cue','method'],'faults.csv')
    save(switch,['regime','step'],'reversal.csv')
    save(learning,['regime','batch'],'training.csv')
    base(arms).groupby('method').mean(numeric_only=True).drop(columns=['seed','price']).to_csv(out/'means.csv')
    main = base(arms).set_index(['seed','method']).net.unstack()
    effects = base(iv).set_index(['seed','regime']).effect.unstack()
    fault = matched[(matched['group']=='common_only')&(matched.cue==-1)]
    post = fault.set_index(['seed','method']).after_error.unstack()
    pre = fault.set_index(['seed','method']).before_error.unstack()
    forecast = fault.set_index(['seed','method']).predicted_error.unstack()
    c = {'over_'+k:main.valid-main[k] for k in main.columns if k!='valid'}
    c.update(valid_rest=effects.valid,null_rest=effects['useless'],reverse_rest=effects.reverse,
             shared_error_reduction=post.blind-post.valid,
             shared_within_reduction=pre.valid-post.valid,
             shared_risk_increase=forecast.valid-forecast.without_common,
             no_check_gain=main.no_check-main.blind_skip,probe_gain=main.probe_only-main.blind,
             steer_gain=main.steering_only-main.blind,adapted_reverse=main.reverse-main.frozen_reverse)
    c = pd.DataFrame(c)
    c.to_csv(out/'paired.csv')
    pd.DataFrame([dict(contrast=k,**stats(c[k])) for k in c]).to_csv(out/'intervals.csv',index=False)
    result = test(c,float(np.loadtxt(out/'threshold.txt')))
    result.to_csv(out/'criteria.csv',index=False)
    with open(out/'decision.txt','w') as f:
        print('primary passed',bool(result.passed.iloc[0]),file=f)
        print('confirmed secondary tests',int(result.passed.iloc[1:].sum()),'of 6',file=f)
        print('independent Level 9 unverified',file=f)
    for i in range(0,SEEDS,5):
        files = [out/f'{name}{seed:02}.csv' for seed in range(i,i+5)
                 for name in ('arms','agree','intervene','matched','switch','learning')]
        files.extend(out/f'model{seed:02}.npz' for seed in range(i,i+5))
        pack(out,f'seeds{i:02}-{i+4:02}.zip',files)


if __name__=='__main__':
    report(Path(sys.argv[1]))
