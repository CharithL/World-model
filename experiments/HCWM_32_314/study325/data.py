"""Common simulator reader. Route and outcome arrays are kept outside the policy inputs."""
from pathlib import Path
import numpy as np
from study324.study import N,I

def read(folder,pair,seed=3730000):
    rng=np.random.default_rng(seed+pair)
    raw=np.stack([np.fromfile(Path(folder)/f'{31101+2*pair+k}.raw','f').reshape(N,618) for k in range(2)],axis=1)
    assert np.isfinite(raw).all() and np.array_equal(raw[:,0,547],raw[:,1,547])
    x=raw[I[:,None],rng.integers(2,size=(N,1))^np.arange(2)]
    hist=x[:,:,:544].reshape(N,2,16,34)
    query=x[:,:,548:].reshape(N,2,2,35)
    assert np.array_equal(query[:,0,:,34],query[:,1,:,34])
    assert (query[:,0,0,34]!=query[:,0,1,34]).all()
    def chain(p):
        flips=rng.random((N,17))<p
        flips[:,0]=rng.integers(2,size=N)
        return flips.cumsum(1)%2
    route=chain(.25)
    polarity=chain(.04)
    cmd=2*rng.integers(2,size=(N,17))-1
    movement=cmd*(1-2*(route^polarity))
    assert np.array_equal(movement[:,-1],cmd[:,-1]*(1-2*((1-route[:,-1])^(1-polarity[:,-1]))))
    events=2*hist[:,:,:,32:34]-1
    past=events[I[:,None],route[:,:16],np.arange(16)]
    cue=np.stack([cmd,movement],axis=2).astype('f')
    def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-8)
    cos=unit(hist[:,:,:,:32])@unit(query[:,:,:,:32]).swapaxes(-1,-2)
    cos=cos.transpose(0,3,2,1)
    masks=((query[:,0,:,34].astype(int)[:,:,None]>>np.arange(8))&1).astype('f')
    evidence=(past,cue,x[:,:,544:547].reshape(N,6),masks,cos)
    truth=2*query[I,route[:,-1],:,32:34]-1
    partner=2*query[I,1-route[:,-1],:,32:34]-1
    return evidence,truth,partner,x[:,0,547],rng,route

def subset(truth,partner,task,taskid,event):
    y=truth[:,:,event];p=partner[:,:,event]
    valid=(task==taskid)&(y[:,0]!=y[:,1])
    opposite=valid&(p[:,0]==y[:,1])&(p[:,1]==y[:,0])
    assert opposite.any()
    return valid,opposite

def accuracy(values,events,event):
    # Two opposite incentives. A constant preference gets half credit.
    v=values[:,0]-values[:,1]
    direction=events[:,0,event]-events[:,1,event]
    return np.mean([.5+.5*np.sign(direction*sign*(v[:,0]+sign*v[:,1+event])) for sign in (-1,1)],axis=0)
