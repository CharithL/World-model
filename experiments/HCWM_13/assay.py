from evolve import *
import pandas as pd
lib.evaluate.restype=c_float
lib.replay.restype=None
def ptr(x):return c_void_p(x.ctypes.data)
def scenes(seed,gap,moving):
 r=np.random.default_rng(400000+seed+100*gap+1000*moving)
 n=4096;T=4+gap
 f,p=r.integers(9,size=(2,n));v,b=r.choice([-1,1],size=(2,n))
 x=np.zeros((n,T,4),np.int32)
 for t in range(T):
  m=r.integers(-1,2,n) if t and moving else np.zeros(n,int)
  if t:f=(f+v-m)%9;p=(p+b-m)%9
  if t<4:x[:,t,0]=f;x[:,t,1]=p;x[:,t,3]=1
  x[:,t,2]=m
 assert not x[:,4:,:2].any()
 return x,f,v,r.permutation(n)
def probe(h,f,v,perm):
 n=len(h)//2
 z=(h-h[:n].mean(0))/(h[:n].std(0)+1e-5)
 y=np.c_[np.eye(9)[f],v,np.eye(9)[f[perm]]]
 def read(a):
  a=np.c_[a,np.ones(len(a))]
  w=np.linalg.solve(a[:n].T@a[:n]+2*np.eye(a.shape[1]),a[:n].T@y[:n])
  q=a[n:]@w
  return (q[:,:9].argmax(1)==f[n:]).mean(),(np.sign(q[:,9])==v[n:]).mean(),(q[:,10:].argmax(1)==f[perm[n:]]).mean()
 i,j=np.triu_indices(10)
 return (*read(z),*read(np.c_[z,z[:,i]*z[:,j]]))
def assay(s):
 d=dna[s]
 rows=[];probes=[]
 sets=[(gap,m,*scenes(s,gap,m)) for gap,m in [(3,1),(3,0),(6,1)]]
 for name,group,plastic in [('ancestor',d[0,0],1),('selected',d[0,1],1),('drift',d[1,1],1),('fixed',d[2,1],0),('disabled',d[0,1],0),('ancestor_off',d[0,0],0)]:
  for i,g in enumerate(group[:8]):
   life=[lib.evaluate(ptr(g),600000+1000*s,plastic,gap) for gap in (3,0,6)]
   a=np.tanh(g[-6:])
   rows.append([s,name,i,*life,.5+.45*a[0],.16*a[1]*plastic,.5+.48*a[2],.5+.5*a[3],.95+.85*a[4],.85+.145*a[5]])
   for gap,m,x,f,v,perm in sets:
    h=np.empty((len(x),10),np.float32)
    lib.replay(ptr(g),ptr(x),len(x),x.shape[1],plastic,ptr(h))
    probes.append([s,name,i,gap,m,*probe(h.astype(float),f,v,perm)])
 return rows,probes
if __name__=='__main__':
 dna=np.load('genomes.npz')['dna']
 with Pool(6) as pool:
  a,b=zip(*pool.map(assay,range(24)))
 pd.DataFrame(sum(a,[]),columns='seed arm member life clear long leak eta trace inhibition recurrence retention'.split()).to_csv('ecology.csv',index=False)
 pd.DataFrame(sum(b,[]),columns='seed arm member gap moving location direction shuffled quadratic qdir qshuffle'.split()).to_csv('probes.csv',index=False)
