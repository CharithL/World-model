"""Compare hidden route, evaluation-only routing and order-preserving regressions."""
from itertools import product
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import t
from study324.study import features,fit,scores,N,I
from study325.data import read,accuracy,subset

def design(obs,opt,mode,order=None):
    if mode in ('full','preferences'):
        return features(obs,opt,mode)
    past,cue,strength,masks,cos=obs
    s=cos[I,opt]
    relative=cue.prod(2)
    rel=relative[:,:16]*relative[:,16:]
    # A fixed basis shared by both temporal fits. The ordered model has separate lag weights.
    h=np.concatenate([np.ones((N,16,1),'f'),past],axis=2)
    k=np.concatenate([s,s*s],axis=2)
    z=(h[:,:,:,None]*k[:,:,None,:]).reshape(N,16,-1)
    z=np.concatenate([z,z*rel[:,:,None]],axis=2)
    if order is not None:z=z[I[:,None],order]
    temporal=z.mean(1) if mode=='pooled' else z.reshape(N,-1)
    static=masks[I,opt,:,None]*np.column_stack((np.ones(N,'f'),strength))[:,None,:]
    return np.column_stack([static.reshape(N,-1),temporal])

def learn(folder,out):
    parts={mode:[] for mode in ['full','preferences','pooled','ordered']}
    for pair in range(4):
        obs,y,_,task,rng,_=read(folder,pair)
        assert np.isin(task,[0,3,4]).all()
        opt=rng.integers(2,size=N)
        stakes=rng.uniform(-1,1,(N,2))
        reward=(y[I,opt]*stakes).sum(1)
        for mode in parts:
            parts[mode].append((design(obs,opt,mode),stakes,reward))
    models={k:fit(v) for k,v in parts.items()}
    np.savez(out/'models.npz',**{f'{k}_{j}':a for k,net in models.items() for j,a in enumerate(net)})
    return models

def predict(model,obs,mode,order=None):
    return np.stack([scores(model,design(obs,j,mode,order)) for j in (0,1)],axis=1)

def same_stream(obs,which):
    cs=np.take_along_axis(obs[-1],which[:,None,None,None],axis=-1)
    assert cs.shape==(N,2,16,1)
    return (*obs[:-1],np.repeat(cs,2,axis=3))

def sim(obs,keep=None):
    s=obs[-1].mean(3)
    if keep is not None:s=s*keep[:,None]
    return np.concatenate([np.zeros((N,2,1)),s@obs[0]],axis=2)

def test(folder,pair,models):
    obs,y,other,task,rng,route=read(folder,pair)
    assert np.isin(task,[1,2]).all()
    final=route[:,-1]
    order=rng.random((N,16)).argsort(1)
    perm=final.copy()
    for t in (1,2):
        ix=task==t
        perm[ix]=rng.permutation(final[ix])
        assert perm[ix].sum()==final[ix].sum()
    vals={m:predict(net,obs,m) for m,net in models.items()}
    vals['time_shuffle']=predict(models['ordered'],obs,'ordered',order)
    vals['simple']=sim(obs)
    for key,which in [('known',final),('route_shuffle',perm),('wrong',1-final)]:
        view=same_stream(obs,which)
        vals[key]=predict(models['full'],view,'full')
        if key=='known':
            vals['known_simple']=sim(view)
            vals['known_history']=sim(view,route[:,:16]==final[:,None])
    assert all(np.isfinite(v).all() for v in vals.values())
    rows=[]
    for ti,e in product((1,2),(0,1)):
        valid,opp=subset(y,other,task,ti,e)
        metrics={m:accuracy(v,y,e) for m,v in vals.items()}
        for m in ['full','pooled','ordered','preferences','simple','time_shuffle']:
            assert np.all(metrics[m][opp]+accuracy(vals[m],other,e)[opp]==1)
        for label,ix in [('opposite',opp),('discordant',valid)]:
            row=dict(pair=pair+1,task=ti,event=['answer','check'][e],panel=label,n=int(ix.sum()),
                     **{m:a[ix].mean() for m,a in metrics.items()})
            row['route_gain']=row['known']-row['route_shuffle']
            for m in ['pooled','time_shuffle','preferences','simple']:
                row['gain_'+m]=row['ordered']-row[m]
            rows.append(row)
    print('Completed evaluation pair',pair+1,flush=True)
    return rows

def tables(df,out,tests):
    assert not df.duplicated(['pair','task','event','panel']).any()
    df.to_csv(out/'pairs.csv',index=False)
    rows=[]
    for (ti,ev,panel),group in df.groupby(['task','event','panel']):
        assert len(group)==8 and group.pair.nunique()==8
        for key in df.columns.drop(['pair','task','event','panel']):
            mean=group[key].mean()
            w=t.ppf(.975,7)*group[key].sem()
            rows.append(dict(task=ti,event=ev,panel=panel,metric=key,mean=mean,lo=mean-w,hi=mean+w))
    summary=pd.DataFrame(rows)
    assert np.isfinite(summary[['mean','lo','hi']]).all().all()
    summary.to_csv(out/'summary.csv',index=False)
    criteria=summary[summary.panel.eq('opposite')&summary.metric.isin(tests)].copy()
    assert len(criteria)==4*len(tests)
    criteria['threshold']=criteria.metric.map(tests)
    criteria['passed']=(criteria.lo>criteria.threshold).astype(int)
    criteria.to_csv(out/'criteria.csv',index=False)
    print(criteria.to_string(index=False))

if __name__=='__main__':
    folder,out=map(Path,sys.argv[1:3])
    models=learn(folder,out)
    df=pd.DataFrame([r for pair in range(4,12) for r in test(folder,pair,models)])
    tables(df,out,dict(known=.55,route_gain=0.,ordered=.55,gain_pooled=0.,gain_time_shuffle=0.,
                       gain_preferences=0.,gain_simple=0.))
