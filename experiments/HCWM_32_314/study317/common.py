"""Pair-level diagnostics for frozen 3.14 models on new 3.16-style contexts."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from audit import loadnets
from collision import query

def read(folder, seed, warmup=8192):
    raw=np.fromfile(Path(folder)/f'{seed}.raw',dtype='f').reshape(warmup+32768,72)
    assert np.isfinite(raw).all()
    raw[:,64:67]=np.clip(raw[:,64:67]/raw[:warmup,64:67].std(0).clip(.01),-5,5)
    return raw[:warmup],raw[warmup:]

def cells(x,y):
    assert np.array_equal(x[:,32:64],y[:,32:64])
    assert np.array_equal(x[:,[67,70,71]],y[:,[67,70,71]])
    a,b=x[:,68:70],y[:,68:70]
    for task in (1,2):
        for j,key in enumerate(('answer','check')):
            ix=np.flatnonzero((x[:,67]==task)&(a[:,j]!=b[:,j])&(a[:,1-j]==b[:,1-j]))
            assert len(ix)>=30
            goal=np.ones(len(ix),'f') if j==0 else a[ix,0]
            fee,outside=(.125,.4375) if j==0 else (.625,.6875)
            q=query(goal,fee,outside)
            target=(2*a[ix,j]-1)*(1-2*j)
            for sign,v in [(1,a),(-1,b)]:
                assert np.array_equal(sign*target,np.sign((v[ix,0]==goal)-fee*v[ix,1]-outside))
            yield task,key,ix,q,target

def monitor(nets,model,x,y,command,q,target):
    enc,head=nets
    acc=[]
    for first in (0,1):
        a,b=(x,y) if not first else (y,x)
        z=np.c_[a[:,:67],b[:,:32],b[:,64:67]]
        if model=='pref':z[:,:32]=0;z[:,67:99]=0
        scores=[]
        for route in (0,1):
            obs=command if first==route else -command
            w=np.c_[z,command,-command,obs]
            h=enc.f(np.c_[w,q] if model=='direct' else w,True)
            s=head.f(h if model=='direct' else np.c_[h,q])[:,0]
            scores.append(.5+.5*np.sign(s)*target*(1-2*route))
        acc.append(np.stack(scores+[scores[0]*scores[1]],axis=1))
    return np.mean(acc,axis=0)

def output(out,rows,thresholds):
    frame=pd.DataFrame(rows)
    assert len(frame)==96 and not frame.duplicated(['seed','task','event']).any()
    assert np.isfinite(frame.drop(columns='event').values).all()
    pairs=frame.drop(columns='seed').groupby(['task','event','pair']).mean().reset_index()
    assert len(pairs)==48
    summary=[]
    for (task,event),block in pairs.groupby(['task','event']):
        assert len(block)==12
        for metric in block.columns[3:]:
            z=block[metric];m=z.mean();ci=t.ppf(.975,11)*z.sem()
            decision='descriptive'
            if metric in thresholds:decision='pass' if m-ci>thresholds[metric] else 'fail'
            summary.append(dict(task=task,event=event,metric=metric,mean=m,lower=m-ci,upper=m+ci,decision=decision))
    summary=pd.DataFrame(summary)
    for name,df in [('seeds',frame),('pairs',pairs),('summary',summary)]:
        df.to_csv(Path(out)/(name+'.csv'),index=False,float_format='%.10g')
    print(summary.pivot(index='metric',columns=['task','event'],values='mean').round(4))
    print(summary.query("decision != 'descriptive'").round(4).to_string(index=False))
