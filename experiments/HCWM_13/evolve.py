from ctypes import *
import numpy as np
from multiprocessing import Pool
lib=CDLL('./sim.so')
def job(k):
 s,arm=divmod(k,3)
 x=np.zeros((2,32,346),np.float32);log=np.empty(60,np.float32)
 lib.evolve(s,arm,c_void_p(x.ctypes.data),c_void_p(log.ctypes.data))
 return x,log
if __name__=='__main__':
 with Pool(6) as pool:
  x,y=zip(*pool.map(job,range(72),chunksize=1))
 x=np.array(x).reshape(24,3,2,32,346)
 assert np.all(x[:,:,0]==x[:,0:1,0])
 np.savez_compressed('genomes.npz',dna=x,fitness=np.array(y).reshape(24,3,60))
