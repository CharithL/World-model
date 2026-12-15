"""Payoff learning, matched identity supervision and hidden-state intervention."""
import sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from study325.data import N,I,subset,accuracy
from study326.study import sample,channel_values,action,mix,counter
from study328.policy import inputs,expand,Selector
REPS=4

def base():
    with np.load('study326/results/models.npz') as f:
        return [f[f'base{k}'] for k in range(3)]

def train_data(folder):
    parts=[]
    for pair in range(4):
        obs,y,_,task,rng,route,record=sample(folder,pair,4030000)
        assert np.isin(task,[0,3,4]).all()
        raw,q=inputs(obs,record)
        opt=rng.integers(2,size=N)
        stake=rng.uniform(-1,1,(N,2))
        reward=(y[I,opt]*stake).sum(1)
        vals=channel_values(base(),obs)[I,:,opt]
        paid=(vals*np.column_stack([np.ones(N),stake])[:,None]).sum(-1)
        parts.append((raw,q,reward-paid.mean(1),.5*(paid[:,0]-paid[:,1]),1-2*route[:,-1]))
    data={k:np.concatenate(a).astype('f') for k,a in zip(['raw','q','target','half','identity'],zip(*parts))}
    np.savez(folder/'payoff.npz',**{k:v for k,v in data.items() if k!='identity'})
    np.save(folder/'identity.npy',data['identity'])

def train(folder,rep):
    with np.load(folder/'payoff.npz') as f:
        x=expand(f['raw']);q=f['q'];y=f['target'];half=f['half']
    for mode in ['payoff','supervised']:
        # No identity data is loaded until the reward-only training has finished.
        if mode=='supervised':
            y=np.load(folder/'identity.npy')
            half=np.ones_like(y)
        rng=np.random.default_rng(4040000+rep)
        net=Selector(4050000+rep)
        trace=[]
        for epoch in range(20):
            err=[]
            for ix in rng.permutation(len(y)).reshape(-1,256):
                err.append(net.update(x[ix],q[ix],y[ix],half[ix],.003*(1-.85*epoch/19)))
            trace.append(np.mean(err))
        assert np.isfinite(trace).all()
        net.save(folder/f'{mode}{rep}.npz')
        np.savetxt(folder/f'{mode}{rep}.txt',trace,fmt='%.10g')

def bayes(obs,record):
    # With cue fixed, the two hidden polarity values are determined by the two possible routes.
    past,cue=obs[:2]
    expected=action(record)
    tag=cue.prod(2)<0
    p=np.full((N,2),.5)
    for j in range(17):
        if j:
            change=tag[:,j]!=tag[:,j-1]
            stay=.75*np.where(change,.04,.96)
            flip=.25*np.where(change,.96,.04)
            p=p*stay[:,None]+p[:,::-1]*flip[:,None]
        if j<16:p*=np.all(expected[:,j]==past[:,j,None,:],axis=-1)
        assert (p.sum(1)>0).all()
        p/=p.sum(1,keepdims=True)
    return p[:,0]-p[:,1]

def evaluate(folder,pair,nets):
    obs,y,partner,task,rng,route,record=sample(folder,pair,4030000)
    assert np.isin(task,[1,2]).all()
    vals=channel_values(base(),obs)
    raw,q=inputs(obs,record)
    actual=action(record)
    assert np.array_equal(actual[I[:,None],np.arange(16),route[:,:16]],obs[0])
    twin=raw.copy()
    twin[:,:,2:4]=actual[I[:,None],np.arange(16),1-route[:,:16]]
    same=np.all(twin==raw,axis=(1,2))
    hidden=raw.copy();hidden[:,:,4:]=0
    alt=inputs(obs,record[:,:,::-1])[0]
    gap=raw[:,12:].copy();gap[:,:,2:]=0
    x,xt,xa,xh,xg=map(expand,[raw,twin,alt,hidden,gap])
    donor=rng.permutation(N)
    oracle=bayes(obs,record)
    count=counter(obs,record)
    rows=[];channels=[]
    target=1-2*route[:,-1]
    for rep,(net,supervised) in enumerate(nets):
        h=net.stream(x[:,:12]);h2=net.stream(xt[:,:12])
        last=net.stream(x[:,12:],h);other=net.stream(xt[:,12:],h2)
        assert np.array_equal(last[same],other[same])
        assert np.allclose(last,net.stream(x),atol=1.e-5)
        states={'online':last,'reset':net.stream(x[:,-1:]),'gap':net.stream(xg,h),
                'gap_reset':net.stream(xg),'no_scores':net.stream(xh),'swapped':net.stream(xa),
                'twin':other,'twin_four':net.stream(x[:,12:],h2),'random_donor':last[donor]}
        rules={m:net.query(s,q) for m,s in states.items()}
        rules.update(supervised=supervised.query(supervised.stream(x),q),counter=count,bayes=oracle)
        scores={m:(.5+.5*np.sign(g)*target).mean() for m,g in rules.items()}
        channels.append(dict(pair=pair+1,seed=rep,identical=int(same.sum()),**scores,
            bayes_expected=(.5+.5*np.abs(oracle)).mean(),reset_gain=scores['online']-scores['reset'],
            gap_gain=scores['gap']-scores['gap_reset'],swap_loss=scores['online']-scores['twin'],
            donor_difference=scores['random_donor']-scores['twin'],over_counter=scores['online']-scores['counter']))
        for ti in [1,2]:
            for e in [0,1]:
                valid,opp=subset(y,partner,task,ti,e)
                v={m:accuracy(mix(vals,g),y,e) for m,g in rules.items()}
                for panel,ix in [('opposite',opp),('discordant',valid)]:
                    r={m:a[ix].mean() for m,a in v.items()}
                    rows.append(dict(pair=pair+1,seed=rep,task=ti,event=['answer','check'][e],panel=panel,
                                     n=ix.sum(),**r,reset_gain=r['online']-r['reset']))
    return channels,rows

def report(folder,out):
    nets=[tuple(Selector.load(folder/f'{m}{rep}.npz') for m in ('payoff','supervised')) for rep in range(REPS)]
    runs=[evaluate(folder,p,nets) for p in range(4,12)]
    chan=pd.DataFrame([a for block,_ in runs for a in block])
    score=pd.DataFrame([a for _,block in runs for a in block])
    assert len(chan)==32 and len(score)==256
    chan.to_csv(out/'channels.csv',index=False)
    score.to_csv(out/'scores.csv',index=False)
    rows=[];tests=[]
    def add(name,d,thresholds):
        x=d.drop(columns='seed').groupby('pair').mean()
        assert len(x)==8
        for k in x.columns:
            mid=x[k].mean();half=t.ppf(.975,7)*x[k].sem()
            row=dict(endpoint=name,metric=k,mean=mid,lo=mid-half,hi=mid+half)
            rows.append(row)
            if k in thresholds:tests.append(dict(**row,threshold=thresholds[k],passed=int(row['lo']>thresholds[k])))
    add('identity',chan,dict(online=.70,reset_gain=.03,gap_gain=.02,swap_loss=.10,donor_difference=.05,over_counter=0.))
    for (ti,ev,panel),d in score.groupby(['task','event','panel']):
        add(f'{ti}_{ev}_{panel}',d.drop(columns=['task','event','panel']),
            dict(online=.55,reset_gain=0.) if panel=='opposite' else {})
    assert len(tests)==14 and np.isfinite(pd.DataFrame(rows)['mean']).all()
    pd.DataFrame(rows).to_csv(out/'summary.csv',index=False)
    pd.DataFrame(tests).to_csv(out/'criteria.csv',index=False)
    with zipfile.ZipFile(out/'models.zip','w') as pack:
        for mode in ('payoff','supervised'):
            for rep in range(REPS):
                for ext in ('npz','txt'):
                    f=folder/f'{mode}{rep}.{ext}'
                    pack.writestr(zipfile.ZipInfo(f.name),f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    print(pd.DataFrame(tests).to_string(index=False))

if __name__=='__main__':
    folder=Path(sys.argv[1])
    if sys.argv[2]=='data':train_data(folder)
    elif sys.argv[2]=='report':report(folder,Path(sys.argv[3]))
    else:train(folder,int(sys.argv[2]))
