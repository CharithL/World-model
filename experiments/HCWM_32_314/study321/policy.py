"""Shared candidate network with short and long observation windows."""
import numpy as np
from core import Net
from study320.selector import Policy

class Temporal(Policy):
    def __init__(self,seed,direct=False):
        rng=np.random.default_rng(seed)
        self.history=Net(rng,[6,16,8])
        self.readout=Net(rng,[27,24,1])
        self.direct=direct

    def encode(self,history):
        n,c,k,_=history.shape
        z=self.history.f(history.reshape(-1,6)).reshape(n,c,k,8)
        return np.concatenate([z.mean(2),z[:,:,-4:].mean(2),z[:,:,-1]],2)

    def logits(self,h,move,margins=None):
        # The frozen 3.20 parent expects 11 features. Three windows need 27.
        z=margins if self.direct else np.zeros_like(move[:,:,0])
        x=np.concatenate((h,move,z[:,:,None]),axis=2)
        assert x.shape[1:]==(4,27)
        return self.readout.f(x.reshape(-1,27)).reshape(-1,4)

    def update(self,hist,move,margins,utility,lr):
        n,c,k,_=hist.shape
        values=self.logits(self.encode(hist),move,margins)
        if self.direct:
            y=values.mean(1);grad=np.full_like(values,.25)
        else:
            w=np.exp(values-values.max(1,keepdims=True))
            w/=w.sum(1,keepdims=True)
            y=(w*margins).sum(1)
            grad=w*(margins-y[:,None])
        err=y-utility
        back=self.readout.b((grad*(err[:,None]/n)).reshape(-1,1),lr)
        delta=np.repeat(back[:,None,:8]/k,k,axis=1)
        delta[:,-4:]+=back[:,None,8:16]/4
        delta[:,-1]+=back[:,16:24]
        self.history.b(delta.reshape(-1,8),lr)
        return float(np.mean(err**2))
