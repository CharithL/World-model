from pathlib import Path
import numpy as np,pandas as pd
frames=list(sorted(Path('runs').glob('*.csv')))
cols=['seed','env','arm','test','life','first','repeat']+['t%d'%i for i in range(64)]
d=pd.concat([pd.read_csv(p,names=cols) for p in frames],ignore_index=True)
assert len(d)==24*4*3*7 and not d.isna().any().any()
assert not d.duplicated(cols[:4]).any()
for k,names in zip(cols[1:4],[['stable','one','six','reversal'],['mod','plain','fixed'],['normal','off','reset','noise','delay','founder','new']]):
 d[k]=d[k].map(dict(enumerate(names)))
for label,start,end in [('early',0,8),('pre',24,32),('post',32,40),('last',56,64)]:
 d[label]=d[['t%d'%i for i in range(start,end)]].mean(axis=1)
q=d.set_index(cols[:4]).sort_index()
def series(env,arm='mod',test='normal',metric='life'):
 return q.loc[(slice(None),env,arm,test),metric].values
for env in d.env.unique():
 assert np.array_equal(series(env,'fixed'),series(env,'fixed','off'))
 for a in ['mod','plain','fixed']:
  assert np.array_equal(series(env,a) if env=='six' else series(env,a,'new'),series(env,a,'new'))
  assert np.all(series(env,a,'normal','life')<=64)
d.to_csv('results.csv',index=False)
m=d.groupby(['env','arm','test'])[cols[4:7]+['early','pre','post','last']].mean();m.to_csv('means.csv')
print(m.loc[(slice(None),slice(None),['normal']),:].round(3).to_string())
print(m.life.unstack().round(3).to_string())
rng=np.random.default_rng(993)
ix=rng.integers(24,size=(20000,24))
rows=[]
def ci(label,x):
 rows.append([label,x.mean(),*np.percentile(x[ix].mean(1),[2.5,97.5]),(x>0).sum()])
def diff(e):return series(e)-series(e,'fixed')
ci('six vs stable interaction',diff('six')-diff('stable'))
for e in ['stable','one','six','reversal']:
 ci(e+' mod minus fixed',diff(e))
 ci(e+' mod minus plain',series(e)-series(e,'plain'))
 for t in ['off','reset','noise','delay','founder']:ci(e+' normal minus '+t,series(e)-series(e,test=t))
 ci(e+' repeat minus first',series(e,metric='repeat')-series(e,metric='first'))
ci('recovery',series('reversal',metric='last')-series('reversal',metric='post'))
v=pd.DataFrame(rows,columns=['contrast','mean','lo95','hi95','positive_seeds']);v.to_csv('intervals.csv',index=False)
print(v.round(3).to_string())
