import numpy as np, pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.signal import lfilter
from multiprocessing import Pool
D=100;H=12;K=5;N=16384;M=4096
def observe(r,L,rho,n,confound=0):
 u=r.normal(size=(n+256,K));a=r.normal(size=len(u));d=r.normal(size=len(u))
 # Independent random exploration or controller command correlated with external disturbance
 if confound:a=.8*u[:,0]+.6*a
 u[:,2]=.6*u[:,2]+.8*a
 u[:,3]=.6*u[:,3]+.8*d
 z=np.column_stack([lfilter([np.sqrt(1-v*v)],[1,-v],u[:,j]) for j,v in enumerate(rho)])[256:]
 x=z@L.T+.065*r.normal(size=(n,D))
 return x,z,a[256:],d[256:]
def first(r,x):
 w=r.normal(size=(D,H))*.01
 for a in np.split(x[:4096],256):
  h=a@w
  w+=.12*((a-h@w.T).T@h/16-.036*w)
 return w
def pair(h,lag):
 c=h[lag:].T@h[:-lag]/(len(h)-lag)
 return (c+c.T)*.5
def compete(c,v):
 # recurrent relaxation of Hebbian weights with ordered lateral inhibition
 w=v.copy()
 for t in range(240):
  u=c@w
  w+=.24*(u-w@np.triu(w.T@u,1)*2)
  w/=np.maximum(np.linalg.norm(w,axis=0),1e-9)
 return w
def corr(z,h):
 z=z-z.mean(0);h=h-h.mean(0)
 return (z.T@h)/np.maximum(np.linalg.norm(z,axis=0)[:,None]*np.linalg.norm(h,axis=0),1e-10)
def job(seed):
 rows=[];effects=[]
 for world in ['distinct','tied','equal','oblique','confounded']:
  r=np.random.default_rng(700+seed)
  rho=np.array([.94,.78,.53,.29,.08])
  if world!='distinct':rho[1]=rho[2]=.65
  if world=='equal':rho[:]=.65
  L=np.linalg.qr(r.normal(size=(D,K)))[0]
  if world=='oblique':
   L=L+.55*np.roll(L,1,axis=1);L/=np.linalg.norm(L,axis=0)
  x,z,a,d=observe(r,L,rho,N,world=='confounded')
  xc,zc,_,_=observe(r,L,rho,M);xt,zt,_,_=observe(r,L,rho,M)
  w=first(r,x);h=x[4096:]@w
  v=r.normal(size=(H,H));v/=np.linalg.norm(v,axis=0)
  def column(q):return q[4096:]@h/len(h)
  motor=column(a);shock=column(d);fake=column(r.permutation(a))
  one=pair(h,1);multi=one+.6*pair(h,3)+.4*pair(h,8)
  outer=lambda t:np.outer(t,t)*6
  systems={'sensory':None,'lag1':one,'multi':multi,'disturbance':multi+outer(shock),'motor':outer(motor),'combined':multi+outer(motor),'shuffled':multi+outer(fake),'both':multi+outer(motor)+outer(shock)}
  for name,c in systems.items():
   b=np.eye(H) if c is None else compete(c,v)
   enc=w@b
   # assign distinct units with separate calibration episodes
   _,idx=linear_sum_assignment(-abs(corr(zc,xc@enc)))
   sc=abs(corr(zt,xt@enc))[np.arange(K),idx]
   delta=L.T@enc
   purity=delta[np.arange(K),idx]**2/np.sum(delta**2,axis=1)
   for j in range(K): rows.append([seed,world,name,j,sc[j],purity[j]])
   if name in ['combined','shuffled','multi']:
    # Action impulse learned by correlation. Diagonal lag rules predict persistence.
    y=h@b;beta=y.T@(a[4096:] if name!='shuffled' else np.roll(a[4096:],1000))/len(h)
    ar=np.clip((y[1:]*y[:-1]).sum(0)/(y[:-1]**2).sum(0),-.99,.99)
    for lag in [0,3,7]:
     pred=enc@(beta*ar**lag)
     true=L[:,2]*.8*np.sqrt(1-rho[2]**2)*rho[2]**lag
     err=np.linalg.norm(pred-true)/np.linalg.norm(true)
     cosine=pred@true/(np.linalg.norm(pred)*np.linalg.norm(true)+1e-12)
     effects.append([seed,world,name,lag,err,cosine,np.linalg.norm(pred),np.linalg.norm(true)])
 return rows,effects
if __name__=='__main__':
 with Pool(7) as pool:
  a,b=zip(*pool.map(job,range(48),chunksize=1))
 pd.DataFrame(sum(a,[]),columns='seed world model source alignment isolation'.split()).to_csv('units.csv',index=False)
 pd.DataFrame(sum(b,[]),columns='seed world model lag relative_error cosine magnitude true_norm'.split()).to_csv('effects.csv',index=False)
