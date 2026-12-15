"""The learner has no access to seed numbers, assignment indices or future outcomes."""
import numpy as np
from core import Net

class Policy:
    def __init__(self,seed,direct=False):
        rng=np.random.default_rng(seed)
        self.history=Net(rng,[6,16,8])
        self.readout=Net(rng,[11,16,1])
        self.direct=direct

    def encode(self,history):
        # Each candidate sees its own command and predictions, plus the common observations.
        n,c,k,_=history.shape
        if not k:return np.zeros((n,c,8),'f')
        return self.history.f(history.reshape(-1,6)).reshape(n,c,k,8).mean(2)

    def logits(self,h,move,margins=None):
        # The selector cannot condition its assignment on the stakes or on the query predictions.
        z=margins if self.direct else np.zeros_like(move[:,:,0])
        return self.readout.f(np.concatenate((h,move,z[:,:,None]),2).reshape(-1,11)).reshape(-1,4)

    def update(self,hist,move,margins,utility,lr):
        n,_,k,_=hist.shape
        hidden=self.encode(hist)
        values=self.logits(hidden,move,margins)
        if self.direct:
            prediction=values.mean(1)
            grad=np.full_like(values,.25)
        else:
            weights=np.exp(values-values.max(1,keepdims=True))
            weights/=weights.sum(1,keepdims=True)
            prediction=(weights*margins).sum(1)
            grad=weights*(margins-prediction[:,None])
        loss=prediction-utility
        back=self.readout.b((grad*(loss[:,None]/n)).reshape(-1,1),lr)
        self.history.b(np.repeat(back[:,:8]/k,k,axis=0),lr)
        return float((loss**2).mean())

    def save(self,path):
        np.savez(path,**{f'{name}{i}':p for name,m in [('h',self.history),('r',self.readout)] for i,p in enumerate(m.p)})

    @classmethod
    def load(cls,path,direct=False):
        obj=cls(0,direct)
        with np.load(path) as z:
            for key,m in [('h',obj.history),('r',obj.readout)]:
                m.p=[z[key+str(i)] for i in range(4)]
                assert all(np.isfinite(p).all() for p in m.p)
        return obj

def choose(logits,priorities):
    # Iid tie breakers, permuted with candidates during the equivariance audit.
    return np.where(logits==logits.max(1,keepdims=True),priorities,-1).argmax(1)
