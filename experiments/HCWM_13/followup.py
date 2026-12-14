import assay as a
from evolve import *
import pandas as pd
lib2=CDLL('./variable.so');lib2.evaluate.restype=c_float
a.lib=lib2
def job(s):
 out=[];bags=[]
 for arm in (3,4,5):
  x=np.zeros((2,32,346),np.float32);log=np.empty(60,np.float32)
  lib2.evolve(s,arm,a.ptr(x),a.ptr(log));bags.append(x)
 assert np.array_equal(bags[0][0],bags[2][0])
 x,f,v,perm=a.scenes(s,3,1)
 for name,group,plastic in [('original',dna[s,0,1],1),('founder',bags[0][0],1),('variable',bags[0][1],1),('neutral',bags[1][1],1),('fixed',bags[2][1],0),('disabled',bags[0][1],0)]:
  for i,g in enumerate(group[:8]):
   vals=[lib2.evaluate(a.ptr(g),600000+1000*s,plastic,k) for k in (3,-3,-1,-2)]
   h=np.empty((len(x),10),np.float32)
   lib2.replay(a.ptr(g),a.ptr(x),len(x),x.shape[1],plastic,a.ptr(h))
   out.append([s,name,i,*vals,(g[:-6]!=0).mean(),*a.probe(h.astype(float),f,v,perm)])
 return out,bags
if __name__=='__main__':
 dna=np.load('genomes.npz')['dna']
 with Pool(6) as pool:rows,bags=zip(*pool.map(job,range(24),chunksize=1))
 np.savez_compressed('sparse.npz',dna=np.array(bags))
 d=pd.DataFrame(sum(rows,[]),columns='seed arm member regular regular_reset irregular irregular_reset density location direction shuffled quadratic qdir qshuffle'.split())
 assert np.allclose(d.query('arm=="original"').regular,pd.read_csv('ecology.csv').query('arm=="selected"').life)
 d.to_csv('follow.csv',index=False)
 print(d.groupby('arm').mean().round(4).to_string())
