"""Frozen body-specific score maps and selection via a calibration movement."""
import numpy as np
from core import Net
class LocalMap:
    def __init__(self,path):
        with np.load(path) as z:
            self.scale=z['scale']
            self.net=Net(np.random.default_rng(0),[1])
            self.net.p=[z['p'+str(i)] for i in range(6)]
            assert all(np.isfinite(v).all() for v in self.net.p)
    def forecast(self,h,mask,scores):
        base=self.net.f(h)
        proposed=self.net.f(h*(1-2*mask))
        return scores+(proposed-base),proposed
    def from_raw(self,h,mask,public):
        return self.forecast(h,mask,np.clip(public/self.scale,-5,5))[0]

def advantage(scores,goal,fee,outside):
    answer=scores[:,0]>0
    check=scores[:,1:].min(1)<=0
    return (answer==goal).astype('f')-fee*check-outside

def choose(margins,command0,observed):
    # The second command is the opposite of the first.
    assert np.all(abs(command0)==abs(observed)) and np.all(command0!=0)
    return np.where(command0==observed,margins[0],margins[1])
