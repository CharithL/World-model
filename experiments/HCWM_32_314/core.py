"""Shared NumPy learning and scoring utilities. Run with OPENBLAS_NUM_THREADS=1."""
import numpy as np
import sys, json
from pathlib import Path
F=np.float32
def pm(x):return 2*x-1
def read(seed,folder='cache'):
    d=np.fromfile(f'{folder}/{seed}.raw',dtype='f').reshape(-1,112)
    assert d.shape==(57344,112) and np.isfinite(d).all()
    B=d[:,40:].reshape(-1,2,36)
    P=d[:,32:35]
    X=np.empty((len(d),2,67),'f')
    X[:,:,:32]=d[:,None,:32]; X[:,:,32:64]=B[:,:,:32];X[:,:,64:]=P[:,None,:]
    X[:,:,64:]/=P[:32768].std(0).clip(.01)
    X[:,:,64:]=X[:,:,64:].clip(-5,5)
    return X,B[:,:,32:],d[:,35],d[:,36].astype(int)
def pref(X):
    Y=X.copy();Y[...,:32]=0
    return Y
T=slice(0,32768);V=slice(32768,40960);E=slice(40960,None)
class Net:
    def __init__(self,rng,dims):
        self.p=[]
        for a,b in zip(dims,dims[1:]):
            self.p.extend([(rng.standard_normal((a,b))*np.sqrt(1.5/(a+b))).astype('f'),np.zeros(b,'f')])
        self.m=[np.zeros_like(a) for a in self.p];self.v=[a.copy() for a in self.m];self.i=0
    def f(self,x,latent=False):
        self.inp=[]
        for j in range(0,len(self.p),2):
            self.inp.append(x)
            x=x@self.p[j]+self.p[j+1]
            if j<len(self.p)-2 or latent:x=np.tanh(x)
        self.last=x;return x
    def b(self,e,lr,latent=False):
        self.i+=1
        alpha=F(lr*np.sqrt(1-.999**self.i)/(1-.9**self.i))
        for j in reversed(range(0,len(self.p),2)):
            if j<len(self.p)-2 or latent:
                h=self.inp[j//2+1] if j<len(self.p)-2 else self.last
                e=e*(1-h*h)
            x=self.inp[j//2]
            g=x.T@e;db=e.sum(0)
            e=e@self.p[j].T if j>0 or not latent else None
            for k,u in [(j,g),(j+1,db)]:
                self.m[k]*=.9;self.m[k]+=.1*u
                self.v[k]*=.999;self.v[k]+=.001*u*u
                self.p[k]-=alpha*self.m[k]/(np.sqrt(self.v[k])+1e-7)
        return e
def save(seed,name,*models,**kw):
    np.savez(f'weights/{seed}_{name}.npz',**{f'n{i}_{j}':p for i,m in enumerate(models) for j,p in enumerate(m.p)},**kw)
def fit(rng,x,y,dims,mask=None,epochs=10,batch=256):
    m=Net(rng,[x.shape[1]]+dims+[y.shape[1]])
    for i in range(epochs):
        for ix in rng.permutation(len(x)).reshape(-1,batch):
            d=m.f(x[ix])-y[ix]
            if mask is not None:d*=mask[ix]
            m.b(d/batch,.004*(1-.85*i/epochs))
    return m
def rank(s,y):
    return ((1+np.sign((s[:,0]-s[:,1])*(y[:,0]-y[:,1])))*.5)
def lin(x,y):
    x=np.column_stack((x,np.ones(len(x),'f')))
    w=np.linalg.solve(x.T@x+np.eye(x.shape[1],dtype='f'),x.T@y)
    return w[:-1],w[-1]
def dump(file,r):
    with open(file,'w') as f:json.dump(r,f,indent=1,allow_nan=False)
class Stats:
    def __init__(self,t):
        self.t=t;self.r={1:{},2:{}}
    def add(self,k,z,idx=None):
        if idx is None:idx=np.ones(len(z),bool)
        for j in [1,2]:
            a=(self.t==j)&idx
            assert a.sum()>0,(k,j)
            self.r[j][k]=float(np.mean(z[a],dtype=np.float64))
    def count(self,k,idx):
        for j in [1,2]:self.r[j][k]=int(((self.t==j)&idx).sum())
