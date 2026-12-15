from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import t
from itertools import product
N=8192
I=np.arange(N)
OUT=Path('study324')

def poly(a):
    z=np.ones((*a.shape[:-1],1),dtype='f')
    for j in range(a.shape[-1]):z=np.concatenate((z,z*a[...,j:j+1]),axis=-1)
    return z

def read(folder,pair):
    rng=np.random.default_rng(3630000+pair)
    raw=np.stack([np.fromfile(folder/f'{31101+2*pair+k}.raw','f').reshape(N,618) for k in range(2)],axis=1)
    assert np.isfinite(raw).all() and np.array_equal(raw[:,0,547],raw[:,1,547])
    x=raw[I[:,None],rng.integers(2,size=(N,1))^np.arange(2)]
    hist=x[:,:,:544].reshape(N,2,16,34)
    query=x[:,:,548:].reshape(N,2,2,35)
    assert np.array_equal(query[:,0,:,34],query[:,1,:,34])
    assert (query[:,0,0,34]!=query[:,0,1,34]).all()
    flips=rng.random((N,17))<.25;flips[:,0]=rng.integers(2,size=N)
    route=flips.cumsum(1)%2
    flips=rng.random((N,17))<.04;flips[:,0]=rng.integers(2,size=N)
    polarity=flips.cumsum(1)%2
    cmd=2*rng.integers(2,size=(N,17))-1
    movement=cmd*(1-2*(route^polarity))
    past=2*hist[I[:,None],route[:,:16],np.arange(16),32:34]-1
    cue=np.stack([cmd,movement],axis=2).astype('f')
    def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-8)
    cos=unit(hist[:,:,:,:32])@unit(query[:,:,:,:32]).swapaxes(-1,-2)
    cos=cos.transpose(0,3,2,1)
    masks=((query[:,0,:,34].astype(int)[:,:,None]>>np.arange(8))&1).astype('f')
    # Return evidence separately from audit-only outcomes. Two commands have opposite signs.
    evidence=(past,cue,x[:,:,544:547].reshape(N,6),masks,cos)
    truth=2*query[I,route[:,-1],:,32:34]-1
    partner=2*query[I,1-route[:,-1],:,32:34]-1
    return evidence,truth,partner,x[:,0,547],rng

def features(evidence,option,mode,order=None):
    past,cue,strength,masks,cos=evidence
    cur=poly(cue[:,-1])
    hist=poly(np.concatenate((past,cue[:,:16]),axis=2))
    mask=masks[I,option]
    static=(mask[:,:,None]*np.column_stack((np.ones(N,'f'),strength))[:,None]).reshape(N,-1)
    sums=hist.mean(1)
    if mode=='full':
        s=cos[I,option]
        if order is not None:s=s[I[:,None],order]
        terms=np.concatenate([s,s*s],axis=-1)
        moments=(hist.transpose(0,2,1)@terms/16).reshape(N,-1)
        sums=np.column_stack([sums,moments])
    joint=(sums[:,:,None]*cur[:,None,:]).reshape(N,-1)
    return np.column_stack([static,joint])

def fit(parts):
    x=np.vstack([r[0] for r in parts]).astype(float)
    stakes=np.vstack([r[1] for r in parts])
    y=np.concatenate([r[2] for r in parts])
    mu=x.mean(0);scale=x.std(0).clip(1.e-6)
    z=np.column_stack([np.ones(len(x)),(x-mu)/scale])
    a=np.concatenate([z,z*stakes[:,0:1],z*stakes[:,1:2]],axis=1)
    w=np.linalg.solve(a.T@a+np.eye(a.shape[1])*(.1*len(a)),a.T@y)
    return mu,scale,w.reshape(3,-1).T

def scores(net,x):
    mu,sd,w=net
    return np.column_stack([np.ones(len(x)),(x-mu)/sd])@w

def train(folder):
    parts={'full':[],'preferences':[]}
    for pair in range(4):
        obs,truth,_,task,rng=read(folder,pair)
        assert np.isin(task,[0,3,4]).all()
        option=rng.integers(2,size=N)
        stake=rng.uniform(-1,1,(N,2))
        reward=(truth[I,option]*stake).sum(1)
        for mode in parts:
            parts[mode].append((features(obs,option,mode),stake,reward))
    nets={mode:fit(rows) for mode,rows in parts.items()}
    np.savez(OUT/'weights.npz',**{f'{m}{j}':v for m,r in nets.items() for j,v in enumerate(r)})
    return nets

def evaluate(folder,pair,nets):
    obs,truth,partner,task,rng=read(folder,pair)
    assert np.isin(task,[1,2]).all()
    order=rng.random((N,16)).argsort(1)
    vals={}
    for mode,net in nets.items():
        vals[mode]=np.stack([scores(net,features(obs,j,mode)) for j in (0,1)],axis=1)
    vals['shuffled']=np.stack([scores(nets['full'],features(obs,j,'full',order)) for j in (0,1)],axis=1)
    with np.load(OUT/'weights.npz') as f:
        clone=[f['full'+str(j)] for j in range(3)]
    detached=np.stack([scores(clone,features(tuple(a.copy() for a in obs),j,'full')) for j in (0,1)],axis=1)
    assert np.array_equal(detached,vals['full'])
    freq=obs[-1].mean(3)@obs[0]
    vals['simple']=np.concatenate([np.zeros((N,2,1)),freq],axis=2)
    def metric(value,event):
        v=value[:,0]-value[:,1]
        direction=truth[:,0,event]-truth[:,1,event]
        return np.mean([.5+.5*np.sign(direction*sign*(v[:,0]+sign*v[:,1+event])) for sign in (-1,1)],axis=0)
    rows=[]
    for taskid,event in product((1,2),(0,1)):
        valid=(task==taskid)&(truth[:,0,event]!=truth[:,1,event])
        opposite=valid&(partner[:,0,event]==truth[:,1,event])&(partner[:,1,event]==truth[:,0,event])
        assert opposite.any()
        v={k:metric(a,event) for k,a in vals.items()}
        rows.append(dict(pair=pair+1,task=taskid,event=['answer','check'][event],n=valid.sum(),
            fraction=valid.sum()/(task==taskid).sum(),opposite_n=opposite.sum(),
            opposite=v['full'][opposite].mean(),**{k:a[valid].mean() for k,a in v.items()}))
    return rows

if __name__=='__main__':
    folder=Path(sys.argv[1])
    nets=train(folder)
    df=pd.DataFrame([r for pair in range(4,12) for r in evaluate(folder,pair,nets)])
    assert len(df)==32
    for k in ['preferences','shuffled','simple']:df['gain_'+k]=df.full-df[k]
    df.to_csv(OUT/'pairs.csv',index=False)
    rows=[]
    for (task,event),d in df.groupby(['task','event']):
        assert len(d)==8 and d.pair.is_unique
        for key in d.columns.drop(['pair','task','event']):
            mid=d[key].mean();half=t.ppf(.975,7)*d[key].sem()
            rows.append(dict(task=task,event=event,metric=key,mean=mid,lo=mid-half,hi=mid+half))
    summary=pd.DataFrame(rows)
    summary.to_csv(OUT/'summary.csv',index=False)
    summary['threshold']=summary.metric.map(dict(full=.60,gain_preferences=0,gain_simple=0,gain_shuffled=0,opposite=.55))
    criteria=summary.dropna(subset=['threshold']).copy()
    assert len(criteria)==20
    criteria['passed']=(criteria.lo>criteria.threshold).astype(int)
    criteria.to_csv(OUT/'criteria.csv',index=False)
