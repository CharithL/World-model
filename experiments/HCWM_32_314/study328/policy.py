"""Streaming recurrent selector. No previous observations are needed by query()."""
import numpy as np

def inputs(obs,record):
    past,cue=obs[:2]
    raw=np.concatenate([cue[:,:16],past,np.tanh(record.reshape(len(past),16,6))],axis=2).astype('f')
    return raw,cue[:,16].astype('f')

def expand(raw):
    i,j=np.triu_indices(10,1)
    return np.concatenate([raw,raw[:,:,i]*raw[:,:,j]],axis=-1)

def command(q):
    return np.column_stack([np.ones(len(q),'f'),q,q[:,0]*q[:,1]])

class Selector:
    def __init__(self,seed):
        rng=np.random.default_rng(seed)
        orth=np.linalg.qr(rng.normal(size=(16,16)))[0]
        self.w=[rng.normal(0,.13,(55,16)).astype('f'),(.8*orth).astype('f'),np.zeros(16,'f'),
                rng.normal(0,.10,(16,4)).astype('f'),np.zeros(4,'f')]
        self.m=[np.zeros_like(w) for w in self.w]
        self.v=[np.zeros_like(w) for w in self.w]
        self.i=0

    def stream(self,x,h=None,trace=False):
        if h is None:h=np.zeros((len(x),16),'f')
        steps=[h]
        a,b,c=self.w[:3]
        drives=(x.reshape(-1,55)@a+c).reshape(len(x),-1,16)
        for step in drives.transpose(1,0,2):
            h=np.tanh(step+h@b)
            if trace:steps.append(h)
        return steps if trace else h

    def query(self,h,q):
        return np.tanh(((h@self.w[3]+self.w[4])*command(q)).sum(1))

    def update(self,x,q,target,half,lr):
        hs=self.stream(x,trace=True)
        g=self.query(hs[-1],q)
        err=half*g-target
        delta=(err*half*(1-g*g)/len(g))[:,None]*command(q)
        grad=[np.zeros_like(w) for w in self.w]
        grad[3]=hs[-1].T@delta
        grad[4]=delta.sum(0)
        dh=delta@self.w[3].T
        dx=np.empty((len(x),16,16),'f')
        for j in range(15,-1,-1):
            z=dh*(1-hs[j+1]**2)
            dx[:,j]=z
            grad[1]+=hs[j].T@z
            dh=z@self.w[1].T
        grad[0]=x.reshape(-1,55).T@dx.reshape(-1,16)
        grad[2]=dx.sum((0,1))
        self.i+=1
        rate=lr*np.sqrt(1-.999**self.i)/(1-.9**self.i)
        for k,d in enumerate(grad):
            self.m[k]=.9*self.m[k]+.1*d
            self.v[k]=.999*self.v[k]+.001*d*d
            self.w[k]-=rate*self.m[k]/(np.sqrt(self.v[k])+1.e-7)
        return np.mean(err**2)

    def save(self,path):
        np.savez(path,**{f'w{k}':w for k,w in enumerate(self.w)})

    @classmethod
    def load(cls,path):
        net=cls(0)
        with np.load(path) as f:
            net.w=[f[f'w{k}'] for k in range(5)]
        return net
