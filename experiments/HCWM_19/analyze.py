import numpy as np,pandas as pd
from multiprocessing import Pool
from pathlib import Path
arms=['plastic','fixed','unstable']
tests=['normal','no_update','blocked','always','new_levels','inverted','conflict_only','reset','founder']
def job(s):
 path=f'runs/{s:02d}'
 e=pd.read_csv(path+'.eco',names='arm test life accuracy inspect unaided trust'.split());e['seed']=s
 e.arm=e.arm.map(dict(enumerate(arms)));e.test=e.test.map(dict(enumerate(tests)))
 g=np.fromfile(path+'.bin',np.float32).reshape(3,2,8,100)
 assert np.all(g[:,0]==g[:1,0])
 a=np.fromfile(path+'.pair',np.uint8).reshape(3,256,8,4,2,2,2,6)
 pa=a[...,5].mean((1,2))/2
 assert np.allclose(pa[1,0],pa[1,2]) and np.allclose(pa[1,1],pa[1,3])
 pairs=[]
 for i,m,c,p,r in np.ndindex(pa.shape):
  pairs.append([s,arms[i],['reliable','weak','weak_weights','reliable_weights'][m],c,p,r,pa[i,m,c,p,r]])
 b=np.fromfile(path+'.probe',np.float32).reshape(3,8,3072,20).astype(float)
 rows=[]
 for i,j in np.ndindex(3,8):
  v=b[i,j];y=v[:,2];cue=((v[:,0]+1)+(v[:,1]+1)/2).astype(int)
  tr=np.arange(len(y))<1536
  # Separate ridge fits within each exact current sensory combination
  def predict(x):
   q=np.zeros(len(y))
   for k in range(4):
    l=(cue==k)&tr;u=(cue==k)&~tr
    z=x[l];mu=z.mean(0);sd=z.std(0)+.02
    z=(z-mu)/sd
    w=np.linalg.solve(z.T@z+12*np.eye(z.shape[1]),z.T@(y[l]-y[l].mean()))
    q[u]=y[l].mean()+(x[u]-mu)/sd@w
   return np.clip(q[~tr],0,1)
  go=v[:,4:5];look=v[:,5:6];activity=v[:,14:]
  mem=v[:,9:13] if i!=1 else v[:,:0]
  features=[v[:,:0],v[:,6:7],activity,mem,np.c_[activity,mem,v[:,13]],np.c_[abs(go),look],v[:,7:9],v[:,3:4],np.c_[activity,mem,v[:,13],abs(go),look]]
  scores=[np.mean((predict(f)-y[~tr])**2) for f in features]
  # Stratified sampling/error association: residual covariance over current-input cells
  inspect=v[~tr,3];yy=y[~tr];cv=den=0
  for k in range(4):
   ix=cue[~tr]==k;u=inspect[ix];cv+=((u-u.mean())*yy[ix]).sum();den+=((u-u.mean())**2).sum()
  rows.append([s,arms[i],j,*scores,cv,den,yy.mean(),inspect.mean()])
 return e,pairs,rows,g
if __name__=='__main__':
 with Pool(6) as pool:e,p,b,g=zip(*pool.map(job,range(24)))
 e=pd.concat(e);p=pd.DataFrame(sum(p,[]),columns='seed arm history agree expensive high_energy inspect'.split())
 b=pd.DataFrame(sum(b,[]),columns='seed arm member input last_error activity weights internal margin shortcut choice full cov var error_rate inspect'.split())
 e.to_csv('survival.csv',index=False);p.to_csv('histories.csv',index=False);b.to_csv('decoders.csv',index=False);np.savez_compressed('genomes.npz',g=np.array(g))
 print(e.groupby(['arm','test']).mean().round(4).to_string())
 print(p.groupby(['arm','history','agree']).inspect.mean().unstack())
 print(b.groupby('arm').mean().round(5).to_string())
