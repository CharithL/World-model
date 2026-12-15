"""Fixed simulator. Only anonymized candidate evidence crosses the policy boundary."""
from pathlib import Path
import sys
import numpy as np
from study319.router import load_map
from study320.data import N,K,REPS,pm,payoff

def source(folder,pair):
    lo=31101+pair*2
    raw=[np.fromfile(Path(folder)/f'{s}.raw',dtype='f').reshape(N,K+1,38) for s in (lo,lo+1)]
    assert np.isfinite(raw).all() and np.array_equal(raw[0][:,:,34:],raw[1][:,:,34:])
    rng=np.random.default_rng(3420000+pair)
    bodies=rng.integers(2,size=N)
    maps=rng.integers(2,size=N)
    idx=np.arange(N)
    chans=bodies[:,None]^np.arange(2)
    states=np.stack([v[:,:,:32] for v in raw],1)[idx[:,None],chans]
    events=np.stack([v[:,:,32:34] for v in raw],1)[idx[:,None],chans]
    pred=np.empty((N,2,2,K+1,2),'f')
    for m in (0,1):
        net=load_map('study319/maps.zip',lo+m).net
        for c in (0,1):
            flat=states[:,c].reshape(-1,32)
            s=np.vstack([net.f(flat[j:j+8192]) for j in range(0,len(flat),8192)])
            pred[idx,c,maps^m]=np.c_[s[:,0]>0,s[:,1:].min(1)<=0].reshape(N,K+1,2)
    pred=pred.reshape(N,4,K+1,2)
    flips=rng.random((N,K+1))<.25
    flips[:,0]=False
    routes=(rng.integers(2,size=(N,1))+flips.cumsum(1))%2
    return dict(events=events,pred=pred,routes=routes,identity=bodies^maps,
                cmd=pm(rng.integers(2,size=(N,K+1))),draw=rng.random((N,K+1)),
                tie=rng.random((N,4)),task=raw[0][:,K,34])

def inputs(src,route,signal,hide=0):
    """signal is a signed movement or zero. hide zeros past realized answer/check observations."""
    n=len(route)
    cmd=src['cmd'][:,None,:]*np.array([1,1,-1,-1],'f')[None,:,None]
    hist=np.empty((n,4,K,6),'f')
    hist[:,:,:,:2]=pm(src['pred'][:,:,:K])
    realized=src['events'][np.arange(n)[:,None],route[:,:K],np.arange(K)]
    hist[:,:,:,2:4]=pm(realized[:,None])
    if hide:hist[:,:,-hide:,2:4]=0
    hist[:,:,:,4]=cmd[:,:,:K];hist[:,:,:,5]=signal[:,None,:K]
    move=np.empty((n,4,2),'f')
    move[:,:,0]=cmd[:,:,K];move[:,:,1]=signal[:,None,K]
    return hist,move

def training(folder):
    parts=[]
    for pair in range(4):
        src=source(folder,pair);rng=np.random.default_rng(3430000+pair)
        route=src['routes']
        hist,move=inputs(src,route,src['cmd']*(-pm(route)))
        goal=rng.integers(2,size=N).astype('f')
        fee=rng.choice(np.array([.25,.75],'f'),size=N)
        outside=rng.choice(np.array([.125,.375,.625,.875],'f'),size=N)
        ix=rng.permutation(N)[:N//2]
        margins=payoff(src['pred'][:,:,K],goal,fee,outside)
        obs=src['events'][ix,route[ix,K],K]
        ret=payoff(obs[:,None],goal[ix],fee[ix],outside[ix])[:,0]
        parts.append((hist[ix],move[ix],margins[ix],ret))
    np.savez(folder/'train.npz',**{k:np.concatenate(a) for k,a in zip(['hist','move','margins','utility'],zip(*parts))})
if __name__=='__main__':training(Path(sys.argv[1]))
