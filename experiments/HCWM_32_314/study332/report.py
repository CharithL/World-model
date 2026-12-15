"""Treat the pairing as the cluster. Four frozen fits share lifetimes and bodies."""
from pathlib import Path
import sys
import zipfile
import numpy as np
import pandas as pd
from scipy.stats import t

PAIRS = list(range(8))+list(range(12,16))


def pack(target,files):
    with zipfile.ZipFile(target,'x') as z:
        for f in files:
            z.writestr(zipfile.ZipInfo(f.name),f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(target) as z:
        for f in files:
            assert z.read(f.name)==f.read_bytes()
    for f in files:
        f.unlink()


def interval(x):
    a = np.asarray(x,dtype=float)
    assert np.isfinite(a).all() and len(a) in (4,8)
    n = len(a)
    mean = a.mean()
    se = a.std(ddof=1)/np.sqrt(n)
    h95,h90 = t.ppf([.975,.95],n-1)*se
    draws = np.random.default_rng(4500000+n).integers(n,size=(10000,n))
    lo,hi = np.quantile(a[draws].mean(1),[.025,.975])
    return dict(n=n,mean=mean,se=se,low=mean-h95,high=mean+h95,
                boot_low=lo,boot_high=hi,low90=mean-h90,high90=mean+h90)


def contrasts(a):
    def diff(col,k='online',other='blend'):
        return a[col][k]-a[col][other]
    c = dict(regret_reduction=-diff('high_regret'),regret_A1_minus_A4=diff('high_regret'),
             high_accuracy=diff('high_accuracy'),high_id=diff('high_id'),
             permuted_id=.5*(diff('identification')+diff('identification','swap')),
             slope_improvement=abs(a.slope.online-1)-abs(a.slope.cal_online-1),
             hard_macro=diff('macro','hard','blend_hard'),soft_macro=diff('macro'),
             hard_answer=diff('answer','hard','blend_hard'),hard_check=diff('check_choice','hard','blend_hard'),
             hard_regret=-diff('high_regret','hard','blend_hard'),
             soft_answer=diff('answer'),soft_check=diff('check_choice'),
             hard_vs_soft=diff('macro','hard','online'),adaptive_hard_vs_soft=diff('macro','blend_hard'),
             id_advantage=diff('identification'),macro_id_advantage=diff('macro_id'),
             opposed_reduction=-diff('opp_regret'),all_reduction=-diff('all_regret'),
             calibrated_reduction=-diff('high_regret','cal_online','cal_blend'),
             calibration_gain=diff('high_regret','online','cal_online'),
             known_route_gain=diff('high_regret','online','true_route'),
             known_outcomes_gain=diff('high_regret','online','exact_online'),
             exact_reduction=-diff('high_regret','exact_online','exact_blend'),
             residual_at_true_route=a.high_regret.true_route,
             residual_at_exact_values=a.high_regret.exact_online,
             hard_exact_reduction=-diff('high_regret','exact_hard','exact_blend_hard'))
    if 'degraded' in a.identification.columns:
        c.update(d1_id=diff('identification','degraded','online'),
                 d1_id_blend=diff('identification','degraded_blend'),
                 d1_changed=a.changed.degraded,d1_changed_blend=a.changed.degraded_blend,
                 d1_check=diff('check','degraded','online'),d1_check_blend=diff('check','degraded_blend'),
                 d2_id=diff('identification','no_scores','online'),
                 d2_regret=diff('high_regret','no_scores_any','online'))
    return pd.DataFrame(c)


def criteria(primary,out):
    defs = [('regret_reduction',.03),('high_accuracy',.02),('permuted_id',0.),
            ('slope_improvement',0.),('hard_macro',0.)]
    rows = []
    for name,delta in defs:
        r = interval(primary[name])
        margin = r['mean']-delta
        p = t.sf(margin/r['se'],r['n']-1) if r['se'] else float(margin<=0)
        rows.append(dict(test=name,**r,threshold=delta,p_one_sided=p))
    adj = 0.
    for rank,r in enumerate(sorted(rows[:4],key=lambda x:x['p_one_sided'])):
        adj = max(adj,min(1.,(4-rank)*r['p_one_sided']))
        r.update(adjusted=adj,alpha=.04)
    rows[-1].update(adjusted=rows[-1]['p_one_sided'],alpha=.01)
    width = rows[0]['high']-rows[0]['mean']
    for r in rows:
        r['pass_threshold'] = width<=.05 and r['adjusted']<=r['alpha']
    pd.DataFrame(rows).to_csv(out/'criteria.csv',index=False)
    decision = 'descriptive only' if width>.05 else ('primary passed' if rows[0]['pass_threshold']
                                                        else 'stop the selector series')
    with open(out/'decision.txt','w') as f:
        print(decision,file=f)
        print('regret precision target achieved',width<=.02,file=f)
        print('regret 90% CI inside +/-0.015',rows[0]['low90']>-.015 and rows[0]['high90']<.015,file=f)


def run(out):
    old = pd.read_csv('study331/results/channels.csv')
    a = old[old.condition.isin(['BS','SB'])].groupby('pair').mean(numeric_only=True)
    pd.DataFrame([dict(test=key,**interval(a['macro_'+x]-a['macro_'+y]))
                  for key,x,y in [('hard','hard','blend_hard'),('soft','online','blend')]
                  ]).to_csv(out/'retrospective331.csv',index=False)
    data = pd.concat([pd.read_csv(out/f'metrics{p:02}.csv') for p in PAIRS],ignore_index=True)
    cells = pd.concat([pd.read_csv(out/f'choices{p:02}.csv') for p in PAIRS],ignore_index=True)
    for df in [data,cells]:
        df['body'] = np.where(df.pair<8,'original','new')
    groups = ['body','schedule','timing']
    cells.groupby(groups+['method','panel','endpoint'])[['n','accuracy','identification']].mean().to_csv(out/'cells.csv')
    data.groupby(groups+['method']).mean(numeric_only=True).drop(columns=['fit','pair']).to_csv(out/'means.csv')
    results,paired = [],[]
    for key,part in data.groupby(groups):
        info = dict(zip(groups,key))
        assert (part.groupby(['pair','method']).size()==8).all()
        a = part.drop(columns=['fit']).groupby(['pair','method']).mean(numeric_only=True).unstack()
        c = contrasts(a)
        paired.append(c.assign(**info).reset_index())
        for k in c:
            results.append(dict(**info,contrast=k,**interval(c[k])))
        if key==('original','standard','scheduled'):
            criteria(c,out)
    pd.concat(paired).to_csv(out/'paired.csv',index=False)
    pd.DataFrame(results).to_csv(out/'contrasts.csv',index=False)
    for p in PAIRS:
        pack(out/f'detail{p:02}.zip',[out/f'{m}{p:02}.csv' for m in ('metrics','choices')])
    fs = sorted((out/'bodies').iterdir())
    assert len(fs)==32
    pack(out/'bodies.zip',fs)
    (out/'bodies').rmdir()


if __name__ == '__main__':
    run(Path(sys.argv[1]))
