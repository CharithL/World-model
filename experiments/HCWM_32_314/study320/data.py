"""Simulator boundary. All four candidate combinations are evaluated, never marked correct."""
from pathlib import Path
import numpy as np
from study319.router import load_map

N=8192
K=16
REPS=4
def pm(a):return 2*a.astype('f')-1

def candidates(folder,pair):
    lo=31101+2*pair
    raw=[np.fromfile(Path(folder)/f'{s}.raw',dtype='f').reshape(N,K+1,38) for s in (lo,lo+1)]
    assert np.array_equal(raw[0][:,:,34:],raw[1][:,:,34:])
    assert np.isfinite(raw).all()
    # Query state is an invertible sign change of the sensory state using the proposed mask.
    # No downstream computation or query output enters the maps.
    rng=np.random.default_rng(3200000+pair)
    body_order=rng.integers(2,size=N)
    map_order=rng.integers(2,size=N)
    trial=np.arange(N)
    hidden=np.stack([v[:,:,:32] for v in raw],axis=1)
    hidden=hidden[trial[:,None],body_order[:,None]^np.arange(2)]
    predictions=np.empty((N,2,2,K+1,2),'f')
    for m in (0,1):
        net=load_map('study319/maps.zip',lo+m).net
        for ch in (0,1):
            flat=hidden[:,ch].reshape(-1,32)
            sc=np.vstack([net.f(flat[j:j+8192]) for j in range(0,len(flat),8192)])
            ev=np.c_[sc[:,0]>0,sc[:,1:].min(1)<=0].reshape(N,K+1,2)
            predictions[trial,ch,map_order^m]=ev
    predictions=predictions.reshape(N,4,K+1,2)
    events=np.stack([v[:,:,32:34] for v in raw],axis=1)
    events=events[trial[:,None],body_order[:,None]^np.arange(2)]
    switch=rng.random((N,K+1))<.25
    switch[:,0]=False
    active=(rng.integers(2,size=(N,1))+switch.cumsum(1))%2
    obs=events[trial[:,None],active,np.arange(K+1)]
    cmd=pm(rng.integers(2,size=(N,K+1)))
    realized=cmd*(-pm(active))
    draw=rng.random((N,K+1))
    def evidence(noise):
        signal=realized*np.where(draw<noise,-1.,1.).astype('f')
        moves=np.empty((N,4,K+1,2),'f')
        moves[:,:,:,0]=cmd[:,None]*np.array([1,1,-1,-1],'f')[None,:,None]
        moves[:,:,:,1]=signal[:,None]
        hist=np.concatenate([pm(predictions[:,:,:K]),np.broadcast_to(pm(obs[:,None,:K]),(N,4,K,2)),moves[:,:,:K]],3)
        return hist,moves[:,:,K]
    # Evaluator-only metadata and realized action outcomes. Never supplied to Policy as identifiers.
    info=dict(task=raw[0][:,K,34],active=active[:,K],switch=switch[:,K],events=events[:,:,K],
              correct=active[:,K]*2+(active[:,K]^body_order^map_order),
              observed=obs[:,K],tie=rng.random((N,4)),random=rng.integers(2,size=N))
    return evidence,predictions[:,:,K],info

def payoff(ev,goal,fee,outside):
    return (ev[:,:,0]==goal[:,None]).astype('f')-ev[:,:,1]*fee[:,None]-outside[:,None]

def training(folder):
    # Only the acting arm gives informative feedback. Use a randomized half of all episodes.
    parts=[]
    for pair in range(4):
        rng=np.random.default_rng(3210000+pair)
        evidence,pred,info=candidates(folder,pair)
        hist,move=evidence(.10)
        goal=rng.integers(2,size=N).astype('f')
        fee=rng.choice(np.array([.25,.75],'f'),size=N)
        outside=rng.choice(np.array([.125,.375,.625,.875],'f'),size=N)
        ix=rng.permutation(N)[:N//2]
        margins=payoff(pred,goal,fee,outside)
        utility=payoff(info['observed'][ix,None],goal[ix],fee[ix],outside[ix])[:,0]
        parts.append((hist[ix],move[ix],margins[ix],utility))
    np.savez(Path(folder)/'train.npz',**{k:np.concatenate(a) for k,a in zip(['hist','move','margins','utility'],zip(*parts))})

if __name__=='__main__':
    import sys
    training(sys.argv[1])
