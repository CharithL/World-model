"""Paired seed-level inference. Separate comparisons for labels and history alone."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import t
from study333.report import pack
from .world import SEEDS,PRIMARY

BOOT = np.random.default_rng(5350000).integers(SEEDS,size=(10000,SEEDS))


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
    specs = [('label_gain',threshold,False),('history_gain',0.,False),
        ('label_effect',0.,False),('history_effect',0.,False),
        ('label_atypical_wrong_benefit',0.,False),('label_typical_wrong_harm',0.,False),
        ('label_sham',.005,True),('history_sham',.005,True),
        ('label_over_direct',0.,False),('history_over_direct',0.,False)]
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


def contrasts(arms,interventions,cells,kind):
    def table(panel):
        m = arms[(arms.kind==kind)&(arms.panel==panel)&(arms.price==PRIMARY)]
        return m.set_index(['seed','arm']).net.unstack()
    x,s = table('base'),table('symmetric')
    controlled = interventions[interventions.kind==kind].set_index(['seed','panel']).effect.unstack()
    c = {'over_'+k:x.full-x[k] for k in x if k!='full'}
    c.update(gain=x.full-x.shuffled,sham=s.neutral-s.neutral_shuffled,effect=controlled.base,
             sham_effect=controlled.symmetric,skip_gain=x.skip-x.blind_skip,
             probe_gain=x.probe_only-x.blind,steering_gain=x.steering_only-x.blind)
    for name in ('typical','atypical'):
        sub = cells[(cells.kind==kind)&(cells.match==name)&(cells.group=='wrong')]
        err = sub.set_index(['seed','arm']).after_error.unstack()
        if name=='typical':
            c['typical_wrong_harm'] = err.full-err.blind
        else:
            c['atypical_wrong_benefit'] = err.blind-err.full
    return pd.DataFrame(c).add_prefix(kind+'_')


def report(out):
    files = ['arms','interventions','cells','training','priors']
    def read(key):
        return pd.concat([pd.read_csv(out/f'{key}{i:02}.csv') for i in range(SEEDS)],ignore_index=True)
    arms,iv,cells,training,priors = [read(k) for k in files]
    assert len(arms)==SEEDS*184 and len(iv)==SEEDS*4 and len(cells)==SEEDS*64
    for frame,cols,key in [(arms,['kind','panel','price','arm'],'panels'),
                           (iv,['kind','panel'],'interventions'),
                           (cells,['kind','match','group','arm'],'errors'),
                           (training,['kind','batch','arm'],'training'),
                           (priors,['kind','feature'],'priors')]:
        frame.drop(columns='seed').groupby(cols).mean(numeric_only=True).to_csv(out/f'{key}.csv')
    c = pd.concat([contrasts(arms,iv,cells,k) for k in ('label','history')],axis=1)
    c.to_csv(out/'paired.csv')
    pd.DataFrame([dict(contrast=k,**stats(c[k])) for k in c]).to_csv(out/'intervals.csv',index=False)
    results = tests(c,float(np.loadtxt(out/'threshold.txt')))
    results.to_csv(out/'criteria.csv',index=False)
    with open(out/'decision.txt','w') as f:
        print('primary passed',bool(results.passed.iloc[0]),file=f)
        print('confirmed secondary tests',int(results.passed.iloc[1:].sum()),'of 9',file=f)
        print('independent Level 9 unverified',file=f)
    for i in range(0,SEEDS,5):
        group = [out/f'{k}{s:02}.csv' for s in range(i,i+5) for k in files]
        group.extend(out/f'model{s:02}.npz' for s in range(i,i+5))
        pack(out,f'seeds{i:02}-{i+4:02}.zip',group)


if __name__=='__main__':
    report(Path(sys.argv[1]))
