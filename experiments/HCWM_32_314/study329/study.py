import sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from study325.data import N,I,subset,accuracy
from study326.study import sample,channel_values,action,mix,counter
from study328.study import base,bayes
from study328.policy import inputs,expand,Selector
from study329.policy import Observer
MODES=('dense','last','payoff')
REPS=4

def audit(raw,folder):
    net=Observer(4140001)
    net.w=[w.astype(float) for w in net.w]
    x=expand(raw[:17].astype(float))
    v=raw[:17].astype(float).copy()
    v[:,7:,2:4]*=-1
    before=net.forward(x)[0]
    after=net.forward(expand(v))[0]
    assert np.array_equal(before[:,:8],after[:,:8])
    assert np.any(before[:,8:]!=after[:,8:])
    rows=[]
    for dense in [True,False]:
        _,grad=net.gradient(x,dense)
        for i,w in enumerate(net.w):
            idx=np.unravel_index(np.abs(grad[i]).argmax(),w.shape)
            orig=w[idx];eps=1.e-5
            w[idx]=orig+eps;hi=net.gradient(x,dense)[0]
            w[idx]=orig-eps;lo=net.gradient(x,dense)[0]
            w[idx]=orig
            numeric=(hi-lo)/(2*eps)
            assert abs(numeric-grad[i][idx])<1.e-6
            rows.append((dense,i,grad[i][idx],numeric,abs(numeric-grad[i][idx]),True))
    pd.DataFrame(rows,columns=['dense','parameter','analytical','finite_difference','absolute_error','causal']).to_csv(folder/'audit.csv',index=False)

def data(folder):
    parts=[]
    for pair in range(4):
        obs,y,_,task,rng,_,record=sample(folder,pair,4130000)
        assert np.isin(task,[0,3,4]).all()
        raw,q=inputs(obs,record)
        opt=rng.integers(2,size=N)
        stake=rng.uniform(-1,1,(N,2))
        reward=(y[I,opt]*stake).sum(1)
        vals=channel_values(base(),obs)[I,:,opt]
        paid=(vals*np.column_stack([np.ones(N),stake])[:,None]).sum(-1)
        parts.append((raw,q,reward-paid.mean(1),.5*(paid[:,0]-paid[:,1])))
    raw,q,y,half=[np.concatenate(p).astype('f') for p in zip(*parts)]
    audit(raw,folder)
    np.save(folder/'observations.npy',raw)
    np.savez(folder/'reward.npz',q=q,y=y,half=half)

def train(folder,rep):
    x=expand(np.load(folder/'observations.npy'))
    for mode in MODES:
        rng=np.random.default_rng(4140000+rep)
        if mode=='payoff':
            with np.load(folder/'reward.npz') as f:q,y,half=f['q'],f['y'],f['half']
            net=Selector(4150000+rep)
        else:net=Observer(4150000+rep)
        trace=[]
        for epoch in range(20):
            lr=.003*(1-.85*epoch/19)
            losses=[]
            for ix in rng.permutation(len(x)).reshape(-1,256):
                if mode=='payoff':losses.append(net.update(x[ix],q[ix],y[ix],half[ix],lr))
                else:losses.append(net.train_step(x[ix],mode=='dense',lr))
            trace.append(np.mean(losses))
        assert np.isfinite(trace).all()
        net.save(folder/f'{mode}{rep}.npz')
        np.savetxt(folder/f'{mode}{rep}.txt',trace,fmt='%.10g')

def evaluate(folder,pair,nets):
    obs,y,partner,task,rng,route,record=sample(folder,pair,4130000)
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
    for rep,(net,last_only,payoff) in enumerate(nets):
        h=net.stream(x[:,:12]);h2=net.stream(xt[:,:12])
        last=net.stream(x[:,12:],h);other=net.stream(xt[:,12:],h2)
        assert np.array_equal(last[same],other[same])
        assert np.allclose(last,net.stream(x),atol=1.e-5)
        states={'online':last,'reset':net.stream(x[:,-1:]),'gap':net.stream(xg,h),
                'gap_reset':net.stream(xg),'no_scores':net.stream(xh),'swapped':net.stream(xa),
                'twin':other,'twin_four':net.stream(x[:,12:],h2),'random_donor':last[donor]}
        rules={m:net.query(s,q) for m,s in states.items()}
        rules.update(last_only=last_only.query(last_only.stream(x),q),payoff=payoff.query(payoff.stream(x),q),
                     counter=count,bayes=oracle)
        scores={m:(.5+.5*np.sign(g)*target).mean() for m,g in rules.items()}
        channels.append(dict(pair=pair+1,seed=rep,identical=int(same.sum()),**scores,
            bayes_expected=(.5+.5*np.abs(oracle)).mean(),reset_gain=scores['online']-scores['reset'],
            gap_gain=scores['gap']-scores['gap_reset'],swap_loss=scores['online']-scores['twin'],
            donor_difference=scores['random_donor']-scores['twin'],over_counter=scores['online']-scores['counter'],
            over_payoff=scores['online']-scores['payoff'],over_last=scores['online']-scores['last_only']))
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
    # Only the first five arrays belong to the deployed selector. The decoder is archived too.
    nets=[tuple(Selector.load(folder/f'{m}{rep}.npz') for m in MODES) for rep in range(REPS)]
    runs=[evaluate(folder,p,nets) for p in range(4,12)]
    chan=pd.DataFrame([a for block,_ in runs for a in block])
    score=pd.DataFrame([a for _,block in runs for a in block])
    assert len(chan)==32 and len(score)==256
    chan.to_csv(out/'channels.csv',index=False)
    score.to_csv(out/'scores.csv',index=False)
    (out/'audit.csv').write_bytes((folder/'audit.csv').read_bytes())
    rows=[];tests=[]
    def add(name,d,thresholds):
        x=d.drop(columns='seed').groupby('pair').mean()
        assert len(x)==8
        for k in x.columns:
            mid=x[k].mean();half=t.ppf(.975,7)*x[k].sem()
            row=dict(endpoint=name,metric=k,mean=mid,lo=mid-half,hi=mid+half)
            rows.append(row)
            if k in thresholds:tests.append(dict(**row,threshold=thresholds[k],passed=int(row['lo']>thresholds[k])))
    add('identity',chan,dict(online=.70,reset_gain=.03,gap_gain=.02,swap_loss=.10,donor_difference=.05,
                              over_counter=0.,over_payoff=.10,over_last=.02))
    for (ti,ev,panel),d in score.groupby(['task','event','panel']):
        add(f'{ti}_{ev}_{panel}',d.drop(columns=['task','event','panel']),
            dict(online=.55,reset_gain=0.) if panel=='opposite' else {})
    assert len(tests)==16 and np.isfinite(pd.DataFrame(rows)['mean']).all()
    pd.DataFrame(rows).to_csv(out/'summary.csv',index=False)
    pd.DataFrame(tests).to_csv(out/'criteria.csv',index=False)
    with zipfile.ZipFile(out/'models.zip','w') as pack:
        for mode in MODES:
            for rep in range(REPS):
                for ext in ('npz','txt'):
                    f=folder/f'{mode}{rep}.{ext}'
                    pack.writestr(zipfile.ZipInfo(f.name),f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    print(pd.DataFrame(tests).to_string(index=False))

if __name__=='__main__':
    folder=Path(sys.argv[1])
    if sys.argv[2]=='data':data(folder)
    elif sys.argv[2]=='report':report(folder,Path(sys.argv[3]))
    else:train(folder,int(sys.argv[2]))
