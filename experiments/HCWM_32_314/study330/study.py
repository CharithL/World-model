"""Frozen embedded memory versus explicit short rules under paired hazard exchange."""
from pathlib import Path
from io import BytesIO
import zipfile,sys
import numpy as np
import pandas as pd
from scipy.stats import t
from study325.data import N,I,subset,accuracy
from study326.study import sample,channel_values,counter,mix,action
from study328.study import base
from study328.policy import Selector,inputs,expand

def load():
    models=[]
    with zipfile.ZipFile('study329/results/models.zip') as z:
        for r in range(4):
            raw=z.read(f'dense{r}.npz')
            with np.load(BytesIO(raw)) as f:
                decoder=[f[f'w{k}'] for k in (5,6,7,8)]
            models.append((Selector.load(BytesIO(raw)),decoder))
    return models

def decoded(dec,record):
    x=np.tanh(record).reshape(-1,3)
    h=np.tanh(x@dec[0]+dec[1])
    y=np.tanh(h@dec[2]+dec[3])
    return np.where(y.reshape(N,16,2,2)>0,1.,-1.).astype('f')

def recent(obs,pred):
    actual,cue=obs[:2]
    match=(pred==actual[:,:,None]).all(3)
    update=match.sum(2)==1
    sign=cue.prod(2)
    saved=np.zeros(N)
    tag=np.zeros(N)
    for j in range(16):
        ix=update[:,j]
        saved[ix]=np.where(match[ix,j,0],1.,-1.)
        tag[ix]=sign[ix,j]
    return saved*tag*sign[:,-1],saved,update

def online(net,obs,record,update):
    raw,q=inputs(obs,record)
    x=expand(raw)
    h=np.zeros((N,16),'f')
    for j in range(16):
        h[update[:,j]]=0
        h=net.stream(x[:,j:j+1],h)
    g=net.query(net.stream(x),q)
    return dict(online=g,hard=np.sign(g),one=net.query(net.stream(x[:,-1:]),q),
                match_reset=net.query(h,q))

def paired(folder,pair,models):
    obs,y,other,task,_,route,record=sample(folder,pair,4230000)
    assert np.isin(task,[1,2]).all()
    code=(obs[1].prod(2)<0).astype(int)
    polarity=code^route
    switched=polarity^polarity[:,:1]^route[:,:1]
    new_pol=route^route[:,:1]^polarity[:,:1]
    assert np.array_equal(switched^new_pol,code)
    assert np.array_equal(switched[:,0],route[:,0])
    exact=action(record)
    assert np.array_equal(exact[I[:,None],np.arange(16),route[:,:16]],obs[0])
    alt_past=exact[I[:,None],np.arange(16),switched[:,:16]]
    alt_obs=(alt_past,*obs[1:])
    change=(switched[:,-1]!=route[:,-1])
    y2=np.where(change[:,None,None],other,y)
    other2=np.where(change[:,None,None],y,other)
    same=(alt_past==obs[0]).all((1,2))
    vals0=channel_values(base(),obs)
    vals1=channel_values(base(),alt_obs)
    assert np.array_equal(vals0[same],vals1[same])
    rows=[];decision=[]
    for seed,(net,dec) in enumerate(models):
        pred=decoded(dec,record)
        origin=None
        for case,hist,track,truth,partner,vals in [
                ('familiar',obs,route,y,other,vals0),('exchanged',alt_obs,switched,y2,other2,vals1)]:
            rule,stay,update=recent(hist,pred)
            methods=online(net,hist,record,update)
            methods.update(recent=rule,stay=stay,exact=recent(hist,exact)[0],counter=counter(hist,record))
            if origin is None:origin=methods
            else:
                for k in methods:assert np.array_equal(methods[k][same],origin[k][same])
            info=dict(pair=pair+1,seed=seed,condition=case)
            target=1-2*track[:,-1]
            identity={k:(.5+.5*np.sign(g)*target).mean() for k,g in methods.items()}
            row=dict(**info,**identity,matched=update.any(1).mean(),identical=same.mean(),
                     different_channel=change.mean(),agreement=(np.sign(rule)==np.sign(methods['online'])).mean())
            for key in ('one','recent','match_reset','stay','counter'):
                row['over_'+key]=identity['online']-identity[key]
            mean_scores={k:[] for k in methods}
            for ti in [1,2]:
                for ev in [0,1]:
                    _,opp=subset(truth,partner,task,ti,ev)
                    vv={k:accuracy(mix(vals,g),truth,ev)[opp].mean() for k,g in methods.items()}
                    label=('majority' if ti==1 else 'parity')+('_answer' if ev==0 else '_check')
                    decision.append(dict(**info,endpoint=label,n=opp.sum(),**vv))
                    row[label]=vv['online']
                    for k,v in vv.items():mean_scores[k].append(v)
            for k,v in mean_scores.items():row['macro_'+k]=np.mean(v)
            row['macro_gain']=row['macro_online']-row['macro_recent']
            rows.append(row)
    return rows,decision

def main(folder,out):
    nets=load()
    runs=[paired(folder,pair,nets) for pair in range(4,12)]
    df=pd.DataFrame([r for block,_ in runs for r in block])
    decisions=pd.DataFrame([r for _,block in runs for r in block])
    assert len(df)==64 and len(decisions)==256
    df.to_csv(out/'channels.csv',index=False)
    decisions.to_csv(out/'scores.csv',index=False)
    rows=[];tests=[]
    for cond,d in df.groupby('condition'):
        by=d.drop(columns=['condition','seed']).groupby('pair').mean()
        assert len(by)==8
        threshold=dict(over_recent=0.,over_match_reset=0.,macro_gain=0.)
        if cond=='familiar':threshold.update(online=.70,over_one=.03,majority_answer=.55,parity_answer=.55)
        for col in by.columns:
            avg=by[col].mean()
            w=t.ppf(.975,7)*by[col].sem()
            row=dict(condition=cond,metric=col,mean=avg,lo=avg-w,hi=avg+w)
            rows.append(row)
            if col in threshold:tests.append(dict(**row,threshold=threshold[col],passed=int(avg-w>threshold[col])))
    assert len(tests)==10
    pd.DataFrame(rows).to_csv(out/'summary.csv',index=False)
    pd.DataFrame(tests).to_csv(out/'criteria.csv',index=False)
    print(pd.DataFrame(tests).to_string(index=False))

if __name__=='__main__':main(*map(Path,sys.argv[1:3]))
