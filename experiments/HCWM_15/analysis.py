from pathlib import Path
import numpy as np,pandas as pd
d=pd.concat([pd.read_csv(f,names='seed world net test probe life stay flip change'.split()) for f in sorted(Path('runs').glob('*.csv'))],ignore_index=True)
assert len(d)==24*4*9*5 and not d.duplicated(list(d.columns[:5])).any()
for col,names in zip(d.columns[1:5],['shared independent two novel','basic pooled','normal no_plastic reset no_pool founder','shared linked unrelated distracted novel']):
 d[col]=d[col].map(dict(enumerate(names.split())))
d['score']=(d.stay+d.flip)/2
d.to_csv('results.csv',index=False)
m=d.groupby(['world','net','test','probe']).mean().drop(columns='seed')
m.to_csv('means.csv')
print(m.loc[(slice(None),slice(None),'normal',slice(None)),:].round(3).to_string())
print(m.loc[(slice(None),'pooled',slice(None),'shared'),:].round(3).to_string())
g=np.stack([np.fromfile(f,np.float32).reshape(4,2,2,8,144) for f in sorted(Path('runs').glob('*.bin'))])
assert (g[:,:,0,0]==g[:,0:1,1,0]).all()
np.savez_compressed('genomes.npz',genes=g)
rng=np.random.default_rng(50)
ix=rng.integers(24,size=(20000,24))
def get(w='shared',n='pooled',t='normal',p='shared',k='score'):
 a=d[(d.world==w)&(d.net==n)&(d.test==t)&(d.probe==p)].sort_values('seed')[k]
 assert len(a)==24
 return a.values
out=[]
def ci(name,x):
 out.append([name,x.mean(),*np.percentile(x[ix].mean(1),[2.5,97.5])])
ci('primary',get()-get('independent'))
for w in ['shared','two','independent','novel']:
 ci(w+' lifespan difference',get(w,k='life')-get(w,'basic',k='life'))
for w,p in [('shared','shared'),('two','linked'),('two','unrelated'),('two','distracted'),('novel','novel')]:
 for k in ['change','score']:
  ci(w+' '+p+' '+k,get(w,p=p,k=k))
ci('selectivity',get('two',p='linked',k='change')-get('two',p='unrelated',k='change'))
v=pd.DataFrame(out,columns=['contrast','mean','low','high']);v.to_csv('contrasts.csv',index=False);print(v.round(4))
