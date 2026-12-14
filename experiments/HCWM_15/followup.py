from pathlib import Path
import numpy as np,pandas as pd
d=pd.concat([pd.read_csv(f,names='seed env member mode regime life stay flip change agreement trace retention gain decay own rate'.split()) for f in sorted(Path('runs').glob('*.lat'))],ignore_index=True)
assert len(d)==24*2*8*4*2
d['score']=(d.stay+d.flip)/2
d.to_csv('lateral.csv',index=False)
x=d.groupby(['env','regime','mode','seed'])[['life','stay','flip','change','agreement','score']].mean()
print(x.groupby(level=[0,1,2]).mean().round(4).to_string())
ix=np.random.default_rng(20).integers(24,size=(20000,24))
rows=[]
for reg in range(2):
 for k in ['life','score','agreement']:
  a=x.loc[3,reg,0][k].values
  for mode in [-1,1,2,3]:
   v=a if mode==-1 else a-x.loc[3,reg,mode][k].values
   rows.append([reg,k,mode,v.mean(),*np.percentile(v[ix].mean(1),[2.5,97.5])])
v=pd.DataFrame(rows,columns='regime metric minus mean low high'.split());print(v.round(4));v.to_csv('lateral_intervals.csv',index=False)
