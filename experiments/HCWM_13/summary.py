import pandas as pd,numpy as np
d=pd.read_csv('ecology.csv');p=pd.read_csv('probes.csv')
assert len(d)==24*6*8 and len(p)==len(d)*3
assert np.isfinite(p.select_dtypes('number')).all().all()
rng=np.random.default_rng(500)
idx=rng.integers(24,size=(20000,24))
rows=[]
def stats(df,measure,condition):
 a=df.groupby(['seed','arm'])[measure].mean().unstack()
 for l,r in [('selected','ancestor'),('selected','drift'),('selected','fixed'),('selected','disabled'),('fixed','ancestor_off'),('ancestor','ancestor_off')]:
  x=(a[l]-a[r]).to_numpy()
  rows.append([condition,measure,l,r,x.mean(),*np.percentile(x[idx].mean(1),[2.5,97.5]),(x>0).sum()])
for m in d.columns[3:]:stats(d,m,'ecology')
for (gap,m),df in p.groupby(['gap','moving']):
 for k in p.columns[5:]:stats(df,k,f'gap{gap}_moving{m}')
res=pd.DataFrame(rows,columns='test metric left right delta low high positive_seeds'.split());res.to_csv('contrasts.csv',index=False)
print(d.groupby('arm').mean().round(4).to_string())
print(p.groupby(['gap','moving','arm']).mean().round(4).to_string())
print(res.query('metric=="life" or (test=="gap3_moving1" and metric in ["location","direction","quadratic"])').round(5).to_string())
fit=np.load('genomes.npz')['fitness']
pd.DataFrame(fit.mean(0).T,columns=['selected','drift','fixed']).to_csv('training.csv',index_label='generation')
