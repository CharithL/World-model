"""3.16. Frozen transfer test. Run via bash study316/run.sh from the parent."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t as student
from audit import loadnets
from collision import query

OUT=Path("study316")
N=32768
def stream(seed,folder):
    raw=np.fromfile(folder/f"{seed}.raw",dtype="f").reshape(8192+N,72)
    assert np.isfinite(raw).all()
    x=raw[8192:].copy()
    x[:,64:67]=np.clip(x[:,64:67]/raw[:8192,64:67].std(0).clip(.01),-5,5)
    assert np.all(x[:,32:64].sum(1)==8)
    return x

def editing(head,latent,events,seed,j,noise):
    D=np.load(f'weights/{seed}_invertDirections.npz')['D']
    other=D[:,1-j]
    direction=D[:,j]-other*((other@D[:,j])/(other@other))
    direction/=np.linalg.norm(direction)
    h=latent.reshape(-1,32)
    delta=(latent[::-1]-latent).reshape(-1,32)
    length=(delta@direction)[:,None]
    def contrast(z):
        def value(g):
            q=np.broadcast_to(query(g,.625,.6875),(len(z),3))
            return head.f(np.c_[z,q])[:,0]
        a,b=value(1),value(0)
        return np.c_[.5*(a-b),-(a+b)/1.25]
    base=contrast(h)
    effect=contrast(h+length*direction)-base
    null=contrast(h+length*noise)-base
    sign=(events[::-1]-events).reshape(-1)
    return float(np.mean((effect[:,j]-null[:,j])*sign)),float(np.mean(abs(effect[:,1-j])))

def evaluate(folder,pair):
    lo=31101+2*pair
    x=[stream(seed,folder) for seed in (lo,lo+1)]
    assert np.array_equal(x[0][:,32:64],x[1][:,32:64])
    assert np.array_equal(x[0][:,[67,70,71]],x[1][:,[67,70,71]])
    events=np.stack([v[:,68:70] for v in x]) # body x context x event
    rng=np.random.default_rng(8310000+pair)
    # Unobserved routing process. Changing controller never alters either body's history.
    switch=rng.random((N//32,32))<.25
    switch[:,0]=False
    active=(rng.integers(2,size=(N//32,1))+switch.cumsum(1))%2
    assert np.array_equal(active[:,1:]!=active[:,:-1],switch[:,1:])
    active=active.ravel();switch=switch.ravel()
    command=(2*rng.integers(2,size=N)-1).astype('f')*2
    changes=events[0]!=events[1]
    for task in (1,2):
        for j,event in enumerate(('answer','check')):
            selected=(x[0][:,67]==task)&changes[:,j]&~changes[:,1-j]
            ix=np.flatnonzero(selected);n=len(ix)
            assert n>0
            actual=active[ix];sw=switch[ix]
            assert sw.any()
            g=np.ones(n,'f') if j==0 else events[0,ix,0]
            stakes=query(g,.125 if j==0 else .625,.4375 if j==0 else .6875)
            outcome=events[:,ix,j]
            target=(2*outcome-1)*(1-2*j)
            # Check that the desired sign follows from the actual act-minus-outside payoff.
            reward=(events[:,ix,0]==g).astype('f')-(.125 if j==0 else .625)*events[:,ix,1]-(.4375 if j==0 else .6875)
            assert np.array_equal(np.sign(reward),target)
            for home in (0,1):
                seed=lo+home
                row=dict(pair=pair+1,seed=seed,task=task,event=event,n=n,switched=int(sw.sum()))
                for model in ('delayed','pref','direct'):
                    enc,head=loadnets(f'weights/{seed}_invert_{model}.npz')
                    results=[]
                    for first in (0,1):
                        # Both body orders. Row k of latent represents physical body k in control.
                        z=np.c_[x[first][ix,:67],x[1-first][ix,:32],x[1-first][ix,64:67]]
                        if model=='pref':
                            z[:,:32]=0;z[:,67:99]=0
                        u=command[ix]
                        def encode(k):
                            observed=u*(1 if k==first else -1) if k is not None else u*0
                            w=np.c_[z,u,-u,observed]
                            return enc.f(np.c_[w,stakes] if model=='direct' else w,True)
                        def score(h):
                            return head.f(h if model=='direct' else np.c_[h,stakes])[:,0]
                        h=np.stack([encode(k) for k in (0,1)])
                        pred=np.stack([np.sign(score(v)) for v in h])
                        hits=.5+.5*pred*target
                        noinfo=.5+.5*np.sign(score(encode(None)))[None,:]*target
                        assert noinfo.mean()==.5
                        cols=np.arange(n)
                        metrics=dict(familiar=hits[home].mean(),foreign=hits[1-home].mean(),
                                     both=hits.prod(0).mean(),blind=noinfo.mean(),
                                     live=hits[actual[sw],cols[sw]].mean(),
                                     stale=(.5+.5*pred[1-actual[sw],cols[sw]]*target[actual[sw],cols[sw]]).mean())
                        if model=='delayed':
                            noise=rng.normal(size=(2*n,32)).astype('f')
                            noise/=np.linalg.norm(noise,axis=1,keepdims=True)
                            metrics['edit'],metrics['leak']=editing(head,h,outcome,seed,j,noise)
                        results.append(metrics)
                    for key in results[0]:
                        row[model+'_'+key]=.5*(float(results[0][key])+float(results[1][key]))
                for model in ['direct','pref']:
                    row['foreign_minus_'+model]=row['delayed_foreign']-row[model+'_foreign']
                row['live_minus_stale']=row['delayed_live']-row['delayed_stale']
                row['familiar_minus_foreign']=row['delayed_familiar']-row['delayed_foreign']
                yield row

def summarize(d):
    assert len(d)==96 and not d.duplicated(['seed','task','event']).any()
    assert np.isfinite(d.drop(columns=['event']).values).all()
    groups=['task','event','pair']
    pairs=d.drop(columns=['seed']).groupby(groups).mean().reset_index()
    assert len(pairs)==48
    gates={'delayed_foreign':.70,'delayed_both':.60,'foreign_minus_direct':.05,
           'foreign_minus_pref':.05,'delayed_edit':.30,'delayed_leak':.15}
    rows=[]
    for (task,event),block in pairs.groupby(['task','event']):
        assert len(block)==12
        for key in block.columns:
            if key in groups: continue
            m=block[key].mean();b=block[key].sem()*student.ppf(.975,11)
            decision='descriptive'
            if key in gates:
                passed=m+b<gates[key] if key=='delayed_leak' else m-b>gates[key]
                decision='pass' if passed else 'fail'
            rows.append(dict(task=task,event=event,metric=key,mean=m,lower=m-b,upper=m+b,decision=decision))
    return pairs,pd.DataFrame(rows)

if __name__=='__main__':
    frame=pd.DataFrame(row for p in range(12) for row in evaluate(Path(sys.argv[1]),p))
    pairs,summary=summarize(frame)
    for name,d in [('seeds',frame),('pairs',pairs),('summary',summary)]:
        d.to_csv(OUT/(name+'.csv'),index=False,float_format='%.12g')
    print(summary[summary.decision!='descriptive'].round(4).to_string(index=False))
    print('Smallest cell:',frame.n.min(),'Smallest switch subset:',frame.switched.min())
