import numpy as np,pandas as pd
from multiprocessing import Pool
D=100;H=16;N=4096;M=1024
A=slice(0,30);B=slice(30,70);C=slice(70,100)
def loadings(r,k):
 if k==0:return np.zeros((D,0))
 l=r.normal(size=(D,k))
 return l/np.linalg.norm(l,axis=1,keepdims=True)
def draw(r,l,n,noise=.45):
 z=r.normal(size=(n,l.shape[1]))
 return (z@l.T+r.normal(size=(n,D))*(noise if l.shape[1] else np.sqrt(1+noise**2)))/10,z
def learn(x,w,rate=.36,cost=.018,mask=None):
 w=w.copy()
 for i in range(0,len(x),16):
  a=x[i:i+16];h=a@w
  error=a-h@w.T
  if mask is not None:error*=mask[i:i+16]
  w+=rate*(error.T@h/len(a)-cost*w)
 return w
def stats(w,l):
 u,s,_=np.linalg.svd(w,full_matrices=False)
 k=l.shape[1];q=np.linalg.qr(l)[0]
 alignment=np.linalg.norm(q.T@u[:,:k])**2/k if k else np.nan
 return [(s>.5).sum(),(s@s)**2/np.sum(s**4),alignment,*s]
def score(p,y):
 return np.mean((p*y>0)+.5*(p==0)),np.sum(p*y)/max(1.e-15,np.linalg.norm(p)*np.linalg.norm(y))
def job(args):
 seed,k=args;r=np.random.default_rng(10000+seed+100*k)
 l=loadings(r,k);x,z=draw(r,l,N);y,t=draw(r,l,M)
 w=r.normal(size=(D,H))*.01
 full=learn(x,w)
 dim=[[seed,k,m,*stats(a,l)] for m,a in [('initial',w),('full',full)]]
 mask=np.ones_like(x);side=r.permutation(N)<N//2
 mask[side,A]=0;mask[~side,C]=0
 v=x*mask
 assert not np.any((v[:,A]!=0).any(1)&(v[:,C]!=0).any(1))
 broken=v.copy();broken[:,B]=v[r.permutation(N),B]
 q=learn(v,w,mask=mask)
 dim.append([seed,k,'partial',*stats(q,l)])
 ab=v[:,A].T@v[:,B];bc=v[:,B].T@v[:,C]
 ac=v[:,A].T@v[:,C];assert not ac.any()
 models={'initial':w[A]@w[C].T,'partial':q[A]@q[C].T,'two_hop':ab@bc,'direct':ac,'full':full[A]@full[C].T}
 b=learn(broken,w,mask=mask);models['broken']=b[A]@b[C].T
 if k:
  models['oracle']=np.linalg.solve(l[A]@l[A].T+.45**2*np.eye(30),l[A]@l[C].T)
 pred=[[seed,k,m,*score(y[:,A]@a,y[:,C])] for m,a in models.items()]
 return dim,pred
if __name__=='__main__':
 with Pool(6) as pool:
  dim,pred=zip(*pool.map(job,[(s,k) for k in [0,1,2,3,5,8,12] for s in range(32)]))
 pd.DataFrame(sum(dim,[]),columns='seed k model count pr overlap'.split()+['s%d'%i for i in range(H)]).to_csv('dim.csv',index=False)
 pd.DataFrame(sum(pred,[]),columns='seed k model accuracy cosine'.split()).to_csv('transfer.csv',index=False)
