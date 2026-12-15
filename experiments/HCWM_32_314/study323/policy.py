import numpy as np

def products(x):
    """All square-free monomials. Bit j in a column index includes input j."""
    z=np.ones((*x.shape[:-1],1),dtype='f')
    for j in range(x.shape[-1]):
        z=np.concatenate([z,z*x[...,j:j+1]],axis=-1)
    return z

class Interactions:
    def __init__(self,seed,direct=False):
        self.direct=direct
        self.p=np.random.default_rng(seed).normal(0,.001,(2 if direct else 1,768)).astype('f')
        self.a=np.zeros_like(self.p)
        self.b=np.zeros_like(self.p)
        self.i=0
    def encode(self,h):
        # Three temporal averages before multiplying by current features.
        p=products(h)
        return np.concatenate([p.mean(2),p[:,:,-4:].mean(2),p[:,:,-1]],axis=-1)
    def features(self,z,m):
        return (z[...,None,:]*products(m)[...,None]).reshape(len(m),4,768)
    def logits(self,z,m,margin=None):
        x=self.features(z,m)
        y=x@self.p[0]
        if self.direct:y=y+(x@self.p[1])*margin
        return y
    def update(self,z,m,v,y,lr):
        x=self.features(z,m)
        scores=x@self.p[0]
        if self.direct:
            est=(scores+(x@self.p[1])*v).mean(1)
            e=(est-y)[:,None]/4
            grad=np.stack([(x*e[:,:,None]).sum((0,1)),(x*(e*v)[:,:,None]).sum((0,1))])/len(y)
        else:
            w=np.exp(scores-scores.max(1,keepdims=True))
            w/=w.sum(1,keepdims=True)
            est=(w*v).sum(1)
            e=w*(v-est[:,None])*(est-y)[:,None]
            grad=(x*e[:,:,None]).sum((0,1))[None]/len(y)
        self.i+=1
        self.a=.9*self.a+.1*grad
        self.b=.999*self.b+.001*grad**2
        self.p-=lr*np.sqrt(1-.999**self.i)/(1-.9**self.i)*self.a/(np.sqrt(self.b)+1.e-7)
        return np.mean((est-y)**2)
    def save(self,path):np.savez(path,p=self.p)
    @classmethod
    def load(cls,path,direct=False):
        obj=cls(0,direct)
        with np.load(path) as z:
            assert obj.p.shape==z['p'].shape and np.isfinite(z['p']).all()
            obj.p=z['p']
        return obj
