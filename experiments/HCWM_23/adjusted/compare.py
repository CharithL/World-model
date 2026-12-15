"""Paired selector study. No routing information from the test or survival panels."""
import io, sys, subprocess, zipfile, hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from scipy.stats import t
from rollout import checkpoints
from data import encode, read, action_error
from network import history, fit, forecast, step, H
from evaluate import losses, live, screen

def tally(errors):
    cum=np.pad(np.cumsum(errors,axis=1),((0,0),(1,0)))[:,:-1]
    cum[:,12:]=cum[:,12:]-cum[:,:-12]
    return np.minimum(cum,3).astype('i')

def ranks(z,core):
    group=z.core[:,12]
    y=z.e[:,12].astype(float)
    h=history(core,z.core[:,:12],z.a[:,:12],z.e[:,:12])
    residual=y-forecast(core,h,group)[:,0]
    cut=4096
    tag=tally(z.e)[:,12]
    tab=np.bincount(tag[:cut],weights=y[:cut],minlength=4)/np.maximum(1,np.bincount(tag[:cut],minlength=4))
    def score(outcome,adjust):
        result=[]
        for x in z.x[:,:,12]:
            pos=4*group+x
            n=np.bincount(pos[:cut],minlength=64).reshape(16,4)
            u=np.bincount(pos[:cut],weights=outcome[:cut],minlength=64).reshape(16,4)
            target=outcome[cut:]
            if adjust:
                mu=u.sum(1)/n.sum(1)
                c=(u-mu[:,None]*n)/(8+n)
                c-=(c*n).sum(1,keepdims=True)/n.sum(1,keepdims=True)
                g=group[cut:]
                target=target-(np.bincount(g,weights=target)/np.bincount(g))[g]
            else:
                c=u/(8+n)
                c-=c.mean(1,keepdims=True)
            v=c.ravel()[pos[cut:]]*target
            result.append(v.mean()*np.sqrt(len(v))/max(1.e-12,v.std(ddof=1)))
        return np.array(result)
    scores=dict(legacy=score(y,False),residual=score(residual,False),
                adjusted=score(y,True),adjusted_residual=score(residual,True),
                tally_aware=score(y-tab[tag],True))
    a,_,b=screen(z,core)
    assert np.allclose(a,scores['residual']) and b==scores['legacy'].argmax()
    return scores

def echo_lives(z,u,b,net):
    n,length=z.d.shape
    energy=np.full(n,20.,np.float32)
    h=np.zeros((n,H))
    errors=np.zeros((n,length),int)
    steps=np.zeros(n,int)
    for j in range(length):
        k=4*z.core[:,j]+np.minimum(3,errors[:,max(0,j-12):j].sum(1))
        risk=forecast(net,h,k)
        act=np.argmax((1-risk)*np.float32(.6)-risk*np.float32(3.5)-np.array([0,.8,.8],np.float32),1)
        e=action_error(z.s[:,j],z.d[:,j],act,u[:,j],b[:,j],1.)
        errors[:,j]=e
        active=energy>0
        steps+=active
        change=np.where(e,np.float32(-3.5),np.float32(.6))-(act!=0)*np.float32(.8)
        energy[active]+=change[active]
        h=step(net,h,k,act,e)
    return steps

def run(job):
    i,tmp,out=job
    seed=123000000+1000*i
    nets,_,x=checkpoints(i)
    core=nets['null']
    rng=np.random.default_rng(seed+120)
    echo=int((x+rng.integers(1,8))%8)
    f=tmp/f'{i}.raw'
    with f.open('wb') as stream:
        subprocess.run([tmp/'scenes',str(seed)],stdout=stream,check=True)
    scenes,u,b,cpp=read(f,seed)
    f.unlink()
    obs=encode(scenes,seed+101,'joint',x)
    ref=live(obs['live'],u,b,1.,'core',core)[0]
    assert np.array_equal(live(obs['live'],u,b,1.,'bayes')[0],cpp[:,0,0])
    baseline={k:losses(obs[k],core,obs[k].core) for k in ('select','test')}
    noise={}
    for k in ('screen','fit','select','test','live'):
        z=obs[k]
        noise[k]=rng.integers(4,size=z.d.shape,dtype='i')
        z.x[x]=np.where(rng.random(z.d.shape)<.5,z.x[x],noise[k])
        if k!='live':z.x[echo]=tally(z.e)
    z=obs['screen']
    prev=z.x[echo,:,12].copy()
    for half in np.split(np.arange(len(prev)),2):
        for ab in range(16):
            ix=half[z.core[half,12]==ab]
            z.x[echo,ix,12]=rng.permutation(prev[ix])
    shuffled=ranks(z,core)
    z.x[echo,:,12]=prev
    cache={};rows=[];saved={}
    for setting in ['signal','null']:
        if setting=='null':
            for name in noise:obs[name].x[x]=noise[name]
        for rule,vec in ranks(z,core).items():
            pick=int(vec.argmax())
            def keys(split):
                v=obs[split]
                return 4*v.core+v.x[pick]
            idx=hashlib.sha256(keys('fit').tobytes()).hexdigest()
            if idx not in cache:
                q=obs['fit']
                w,trace=fit(keys('fit'),q.a,q.e,64,seed+103)
                gid='m'+str(len(cache))
                for j,a in enumerate([*w,trace]):saved[gid+'_'+str(j)]=a
                delta={k:baseline[k]-losses(obs[k],w,keys(k)) for k in baseline}
                gain=delta['select']
                se=gain.std(ddof=1)/np.sqrt(len(gain))
                keep=int(gain.mean()>max(.001,3*se))
                v=obs['live']
                steps=echo_lives(v,u,b,w) if pick==echo else live(v,u,b,1.,'candidate',w,pick)[0]
                assert len(steps)==1024 and 1<=steps.min()<=steps.max()<=96
                cache[idx]=dict(model=gid,validation=gain.mean(),se=se,keep=keep,
                    test_gain=delta['test'].mean(),refit_life=steps.mean(),life=(steps if keep else ref).mean())
            sh=int(shuffled[rule].argmax()) if setting=='signal' else -1
            rows.append(dict(pair=i,scene_seed=seed,panel=setting,rule=rule,x=x if setting=='signal' else -1,
                echo=echo,pick=pick,hit=int(pick==x and setting=='signal'),picked_echo=int(pick==echo),
                shuffled_pick=sh,shuffled_echo=int(sh==echo),core=ref.mean(),**cache[idx],
                **{f'score{j}':v for j,v in enumerate(vec)}))
    np.savez(tmp/f'{i}.npz',**saved)
    return rows

if __name__=='__main__':
    tmp,out=map(Path,sys.argv[1:3])
    with ProcessPoolExecutor(max_workers=int(sys.argv[3])) as pool:
        df=pd.DataFrame([row for a in pool.map(run,[(i,tmp,out) for i in range(32)]) for row in a])
    assert len(df)==320 and not df.duplicated(['pair','panel','rule']).any()
    df['gain']=df.life-df.core
    df['kept_hit']=df.keep*df.hit
    df.to_csv(out/'pairs.csv',index=False)
    summary=df.groupby(['panel','rule']).agg({**dict.fromkeys(['hit','picked_echo','shuffled_echo','keep','kept_hit'],'sum'),
        **dict.fromkeys(['test_gain','core','refit_life','life','gain'],'mean')})
    summary.to_csv(out/'summary.csv')
    print(summary.to_string())
    p=df[df.panel=='signal'].pivot(index='pair',columns='rule',values='life')
    rows=[]
    for r in ('adjusted','tally_aware','legacy','residual'):
        d=p.adjusted_residual-p[r]
        w=t.ppf(.975,31)*d.sem()
        rows.append([r,d.mean(),d.mean()-w,d.mean()+w,int((d>0).sum())])
    pd.DataFrame(rows,columns=['subtract','delta','lo','hi','wins']).to_csv(out/'contrasts.csv',index=False)
    with zipfile.ZipFile(out/'weights.zip','w') as archive:
        for i in range(32):
            archive.writestr(zipfile.ZipInfo(f'{i}.npz'),(tmp/f'{i}.npz').read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
