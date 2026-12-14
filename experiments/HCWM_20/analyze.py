import numpy as np,pandas as pd
from multiprocessing import Pool
from pathlib import Path
def run(seed):
 p=f'runs/{seed:02d}'
 g=np.fromfile(p+'.bin',np.float32).reshape(2,2,8,132)
 assert np.array_equal(g[0,0],g[1,0])
 x=np.fromfile(p+'.probe',np.float32).reshape(2,8,6,2048,15).astype(float)
 assert np.array_equal(x[:,:,:,:,:5],np.broadcast_to(x[0,0,:,:,:5],x[:,:,:,:,:5].shape))
 rows=[];rng=np.random.default_rng(44000+seed)
 for arm in range(2):
  for m in range(8):
   a=x[arm,m].reshape(-1,15)
   train=np.arange(len(a))<5*2048
   key=(a[:,0]>0)*6+(a[:,1]-1)*2+(a[:,2]>0)
   y=a[:,4];h=a[:,7:];d=np.eye(4)[a[:,3].astype(int)]
   scores=[];disruption=0;value=0;freq=0
   # For each cell, train a frozen decoder with no held-out feedback.
   for feat in [a[:,:0],h,d,np.c_[h,d],a[:,5:6]]:
    pred=np.zeros(len(a))
    for cell in range(12):
     i=train&(key==cell);j=(~train)&(key==cell)
     z=feat[i];mu=z.mean(0);sd=z.std(0)+.01;z=(z-mu)/sd
     coef=np.linalg.solve(z.T@z+10*np.eye(len(mu)),z.T@(y[i]-y[i].mean()))
     pred[j]=y[i].mean()+(feat[j]-mu)/sd@coef
    scores.append(np.mean((y[~train]-pred[~train].clip(0,1))**2))
   # Swap population activity before the inspection readout, within exact motor/price cells.
   w=g[arm,1,m];drift=np.zeros(8);out=np.empty((2048,8))
   for t,row in enumerate(a[~train]):
    if t%64==0:drift*=0
    out[t]=w[120:128]+drift
    drift=np.clip((.8+.19*np.tanh(w[-2]))*drift+.15*np.tanh(w[-1])*row[7:]*(1 if row[6] else -1)*(1 if row[6] or not row[4] else -1),-1,1)
   u=a[~train];signals=(out*u[:,7:]).sum(1)+w[-4]+u[:,2]*w[-3]
   assert np.allclose(signals,u[:,5],atol=2e-5)
   order=np.tile(np.arange(2048),(12,1))
   for cell in range(12):
    idx=np.flatnonzero(key[~train]==cell)
    for ix in order:ix[idx]=rng.permutation(idx)
   new=(np.einsum('tnh,nh->tn',u[order,7:],out)+w[-4]+u[:,2]*w[-3])>0
   gain=u[:,4]*4-np.where(u[:,2]>0,1.35,.65)
   delta=((u[:,6]-new)*gain).mean()
   rows.append([seed,arm,m,*scores,delta,u[:,6].mean(),new.mean(),u[:,4].mean()])
 e=pd.read_csv(p+'.metrics',names='arm member task test life inspect accuracy intact single common agree opposite'.split())
 return g,rows,e.assign(seed=seed)
if __name__=='__main__':
 with Pool(6) as pool:g,rows,e=zip(*pool.map(run,range(24)))
 np.savez_compressed('genomes.npz',g=np.array(g))
 p=pd.DataFrame(sum(rows,[]),columns='seed arm member baseline hidden disagreement both output energy_gain original_rate swap_rate error'.split())
 p.to_csv('probes.csv',index=False);d=pd.concat(e);d.to_csv('evaluation.csv',index=False)
 print(p.groupby('arm').mean().round(5).to_string())
 print(d.query('task==5').groupby(['arm','test']).mean().round(4).to_string())
