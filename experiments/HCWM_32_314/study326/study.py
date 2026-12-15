"""Use randomized scalar returns to fit a comparison between two anonymous streams."""
import sys
from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd
from study324.study import fit,features,N,I
from study325.data import read,subset,accuracy
from study325.study import same_stream,predict,tables

def sample(folder,pair,seed=3830000):
    obs,y,other,task,rng,route=read(folder,pair,seed)
    # Exactly the random presentation order used by read(). Do not reorder by active identity.
    swap=np.random.default_rng(seed+pair).integers(2,size=(N,1))
    a=np.stack([np.fromfile(folder/f'{31101+2*pair+k}.trace','f').reshape(N,16,3) for k in range(2)],axis=1)
    record=a[I[:,None],swap^np.arange(2)].transpose(0,2,1,3)
    assert np.isfinite(record).all()
    return obs,y,other,task,rng,route,record

def channel_values(model,obs):
    return np.stack([predict(model,same_stream(obs,np.full(N,k)), 'full') for k in (0,1)],axis=1)

def action(score):
    answer=np.where(score[...,0]>0,1.,-1.)
    check=np.where(score[...,1:].min(-1)<=0,1.,-1.)
    return np.stack((answer,check),axis=-1).astype('f')

def products(a,b):
    return (a[...,None]*b[...,None,:]).reshape(*a.shape[:-1],-1)

def basis(obs,record=None,span='long',mask=None):
    past,cue,strength,_,cos=obs
    movement=cue.prod(2)
    relative=movement[:,:16]*movement[:,16:]
    history=np.concatenate((np.ones((N,16,1),'f'),past),axis=2)
    history=np.concatenate((history,history*relative[:,:,None]),axis=2)
    # Interactions among current scores, candidate similarity and past realized behavior.
    a=strength.reshape(N,2,3)
    current=np.concatenate([np.ones((N,2,1),'f'),np.tanh(a),action(a)],axis=-1)
    s=cos.mean(1)
    z=np.stack([np.ones_like(s),s,(cos*cos).mean(1)],axis=-1)
    diff=products(z,current[:,None])[:,:,0]-products(z,current[:,None])[:,:,1]
    raw=products(history,diff)
    blocks=[raw[:,-k:].mean(1) for k in (1,4,16)]
    if record is not None:
        value=np.concatenate([np.tanh(record),action(record)],axis=-1)
        delta=value[:,:,0]-value[:,:,1]
        if mask is not None:delta=delta*mask[:,:,None]
        trace=products(history,delta)
        for k in ((1,) if span=='short' else (1,4,16)):
            blocks.append(trace[:,-k:].mean(1))
    x=np.column_stack(blocks)
    return x

def solve(parts):
    x=np.vstack([p[0] for p in parts]).astype(float)
    half=np.concatenate([p[1] for p in parts])
    y=np.concatenate([p[2] for p in parts])
    rms=np.sqrt((x*x).mean(0)).clip(1.e-5)
    z=(x/rms)*half[:,None]
    w=np.linalg.solve(z.T@z+.002*len(z)*np.eye(z.shape[1]),z.T@y)
    return w/rms

def logs(obs,y,rng):
    opt=rng.integers(2,size=N)
    stake=rng.uniform(-1,1,(N,2))
    reward=(y[I,opt]*stake).sum(1)
    split=rng.permutation(N)
    return opt,stake,reward,split[:N//2],split[N//2:]

def fit_all(folder,out):
    parts=[];cache=[]
    for pair in range(4):
        obs,y,_,task,rng,_,record=sample(folder,pair)
        assert np.isin(task,[0,3,4]).all()
        opt,stake,reward,tr,gate=logs(obs,y,rng)
        parts.append((features(obs,opt,'full')[tr],stake[tr],reward[tr]))
        cache.append((obs,record,opt,stake,reward,gate))
    model=fit(parts)
    gates={k:[] for k in ('fixed','short','long')}
    for obs,record,opt,stake,reward,ix in cache:
        vals=channel_values(model,obs)[ix,:,opt[ix],:]
        paid=(vals*np.column_stack([np.ones(len(ix)),stake[ix]])[:,None]).sum(-1)
        half=.5*(paid[:,0]-paid[:,1])
        residual=reward[ix]-paid.mean(1)
        for mode in gates:
            x=basis(obs,None if mode=='fixed' else record,mode)
            gates[mode].append((x[ix],half,residual))
    weights={k:solve(v) for k,v in gates.items()}
    np.savez(out/'models.npz',**weights,**{f'base{j}':v for j,v in enumerate(model)})
    return model,weights

def mix(vals,g):
    return vals.mean(1)+.5*(vals[:,0]-vals[:,1])*g[:,None,None]

def counter(obs,record):
    past,cue=obs[:2]
    movement=cue.prod(2)
    r=movement[:,-9:-1]*movement[:,-1:]
    actions=action(record[:,-8:])
    advantage=(actions[:,:,0]-actions[:,:,1])*past[:,-8:]
    return np.sign((advantage.sum(2)*r).sum(1))

def evaluate(folder,pair,model,weights):
    obs,y,other,task,rng,route,record=sample(folder,pair)
    assert np.isin(task,[1,2]).all()
    vals=channel_values(model,obs)
    order=rng.random((N,16)).argsort(1)
    gap=np.ones((N,16),'f');gap[:,-4:]=0
    def gate(tag,record=None,mask=None,inp=obs):
        return (basis(inp,record,tag,mask)@weights[tag]).clip(-1,1)
    decisions={'fixed':gate('fixed'),'short':gate('short',record),'long':gate('long',record),
               'cleared':gate('long',record,np.zeros_like(gap)),'gap':gate('long',record,gap),
               'shuffled':gate('long',record[I[:,None],order]),'swapped':gate('long',record[:,:,::-1]),
               'counter':counter(obs,record),'equal':np.zeros(N)}
    reverse=(*obs[:2],obs[2].reshape(N,2,3)[:,::-1].reshape(N,6),obs[3],obs[4][:,:,:,::-1])
    reverse_g=gate('long',record[:,:,::-1],inp=reverse)
    assert np.allclose(reverse_g,-decisions['long'],atol=1.e-6)
    assert np.allclose(mix(vals[:,::-1],reverse_g),mix(vals,decisions['long']),atol=1.e-6)
    score={m:mix(vals,g) for m,g in decisions.items()}
    score['joint']=predict(model,obs,'full')
    score['known']=vals[I,route[:,-1]]
    channel=dict(pair=pair+1,**{m:(.5+.5*np.sign(g)*(1-2*route[:,-1])).mean() for m,g in decisions.items()})
    rows=[]
    for ti,e in product([1,2],[0,1]):
        valid,opp=subset(y,other,task,ti,e)
        perf={k:accuracy(v,y,e) for k,v in score.items()}
        for panel,ix in [('opposite',opp),('discordant',valid)]:
            row=dict(pair=pair+1,task=ti,event=['answer','check'][e],panel=panel,n=ix.sum(),
                     **{k:v[ix].mean() for k,v in perf.items()})
            for k in ['equal','joint']:row['fixed_over_'+k]=row['fixed']-row[k]
            for k in ['fixed','short','shuffled','cleared','counter']:row['long_over_'+k]=row['long']-row[k]
            row['gap_over_cleared']=row['gap']-row['cleared']
            rows.append(row)
    return rows,channel

if __name__=='__main__':
    folder,out=map(Path,sys.argv[1:3])
    model,weights=fit_all(folder,out)
    runs=[evaluate(folder,p,model,weights) for p in range(4,12)]
    pd.DataFrame([c for _,c in runs]).to_csv(out/'channels.csv',index=False)
    df=pd.DataFrame([row for part,_ in runs for row in part])
    tests=dict(fixed=.55,fixed_over_equal=0.,fixed_over_joint=0.,long=.55,long_over_fixed=0.,
               long_over_short=0.,long_over_shuffled=0.,long_over_cleared=0.,gap_over_cleared=0.,long_over_counter=0.)
    tables(df,out,tests)
