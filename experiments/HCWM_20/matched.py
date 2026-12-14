import numpy as np,pandas as pd
from multiprocessing import Pool
def audit(seed):
 g=np.fromfile(f'runs/{seed:02d}.bin',np.float32).reshape(2,2,8,132)
 b=np.fromfile(f'runs/{seed:02d}.probe',np.float32).reshape(2,8,6,2048,15)[0,:,5].astype(float)
 rows=[];rng=np.random.default_rng(49000+seed)
 for m,v in enumerate(b):
  w=g[0,1,m];dst=np.zeros(8);W=[]
  for j,row in enumerate(v):
   if j%64==0:dst*=0
   W.append(w[120:128]+dst)
   dst=np.clip((.8+.19*np.tanh(w[-2]))*dst+.15*np.tanh(w[-1])*row[7:]*(1 if row[6] else -1)*(1 if row[6] or not row[4] else -1),-1,1)
  W=np.stack(W)
  key=(v[:,0]>0)*6+(v[:,1]-1)*2+(v[:,2]>0)
  gain=v[:,4]*4-np.where(v[:,2]>0,1.35,.65)
  for condition,k in enumerate([key,4*key+v[:,3]]):
   order=np.tile(np.arange(len(v)),(12,1))
   for val in np.unique(k):
    ids=np.flatnonzero(k==val)
    for ix in order:ix[ids]=rng.permutation(ids)
   assert np.all(k[order]==k)
   swap=(np.einsum('tnh,nh->tn',v[order,7:],W)+w[-4]+v[:,2]*w[-3])>0
   rows.append([seed,m,condition,((v[:,6]-swap)*gain).mean(),(v[:,6]!=swap).mean()])
 return rows
if __name__=='__main__':
 with Pool(6) as pool:data=pool.map(audit,range(24))
 pd.DataFrame(sum(data,[]),columns='seed member condition energy changed'.split()).to_csv('matched.csv',index=False)
