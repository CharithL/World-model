import pandas as pd,numpy as np
from pathlib import Path
def load(p,headers):
 return pd.concat([pd.read_csv(f,names=headers.split()) for f in sorted(Path('runs').glob(p+'*.txt'))],ignore_index=True)
l=load('lag','seed arm member delayed immediate mix trace modulation first repeat')
r=load('extra','seed reversal offset accuracy life')
assert len(l)==24*4*8 and len(r)==24*5*24
print(l.groupby('arm').mean().round(4).to_string())
r['stage']=np.where(r.offset<0,'before',np.where(r.offset<8,'after','recovered'))
print(r.groupby(['reversal','stage']).accuracy.mean().unstack().round(4))
r.to_csv('timing.csv',index=False);l.to_csv('delay.csv',index=False)
w=l.groupby(['seed','arm']).delayed.mean().unstack()
ix=np.random.default_rng(68).integers(24,size=(20000,24))
for a in [0,2,4]:
 x=(w[3]-w[a]).values
 print('mix minus',a,x.mean(),np.percentile(x[ix].mean(1),[2.5,97.5]))
g=np.stack([np.fromfile(f,np.float32).reshape(4,3,8,108) for f in sorted(Path('runs').glob('??.bin'))])
np.savez_compressed('genomes.npz',main=g,lag=np.stack([np.fromfile(f,np.float32).reshape(4,8,108) for f in sorted(Path('runs').glob('lag*.bin'))]))
for e in range(4):
 print(e,'mean gain',1.6*np.tanh(g[:,e,0,:,-4]).mean(),'trace',.5+.5*np.tanh(g[:,e,0,:,-2]).mean())
