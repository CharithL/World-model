"""Sensor polarity stays hidden. Measured identity enters only after frozen inference."""
from pathlib import Path
from io import BytesIO
import sys, zipfile
import numpy as np
import pandas as pd
from scipy.stats import t
from study323.data import N,K,REPS,source,inputs,pm,payoff
from study321.policy import Temporal
from study323.policy import Interactions
from study320.selector import choose
I=np.arange(N)
OUT=Path('study323')

def polarity(rng,n):
    flips=rng.random((n,K+1))<.04
    flips[:,0]=rng.integers(2,size=n)
    return -pm(flips.cumsum(1)%2)

def fit(folder,rep):
    with np.load(folder/'train.npz') as z:
        h,m,v,y=[z[k] for k in ('hist','move','margins','utility')]
    assert len(y)==16384
    for tag in ['adapt','blind','direct']:
        net=Interactions(3540000+rep,tag=='direct')
        rng=np.random.default_rng(3550000+rep)
        trace=[]
        for ep in range(24):
            errors=[]
            for ix in rng.permutation(len(y)).reshape(-1,256):
                a,b=h[ix],m[ix]
                flip=polarity(rng,len(ix))
                if tag=='blind':flip.fill(0)
                a[:,:,:,5]*=flip[:,None,:K]
                b[:,:,1]*=flip[:,None,K]
                errors.append(net.update(net.encode(a),b,v[ix],y[ix],.003*(1-.85*ep/24)))
            trace.append(np.mean(errors))
        assert np.isfinite(trace).all()
        net.save(folder/f'{tag}{rep}.npz')
        np.savetxt(folder/f'{tag}{rep}.txt',trace,fmt='%.10g')

def cases(z,pair):
    route=z['routes']
    cue=z['cmd']*(-pm(route))
    for tag,h in [('paired',0),('dark',16)]:
        yield tag+'_normal',route,cue,h
        yield tag+'_inverted',1-route,cue,h
    yield 'random',route,cue*polarity(np.random.default_rng(3560000+pair),N),0
    for length in (1,2,4,8,16):
        y=cue.copy()
        y[:,-length-1:]*=-1
        yield f'reversed{length}',route,y,0
    stable=route.copy()
    stable[:,-1]=stable[:,-2]
    switched=stable.copy()
    switched[:,-1]=1-stable[:,-1]
    same=z['cmd']*(-pm(switched))
    yield 'sensor_only',stable,same,0
    yield 'controller_only',switched,same,0

def counter(hist,move,tie):
    # At fixed polarity the movement implies one channel at each past step.
    j=np.arange(K-8,K)
    suggested=(hist[:,0,:,4]!=hist[:,0,:,5]).astype(int)
    now=(move[:,0,0]!=move[:,0,1]).astype(int)
    scores=np.empty((N,4))
    for inv in (0,1):
        for swap in (0,1):
            c=suggested[:,j]^inv
            idx=2*c+(c^swap)
            h=hist[I[:,None],idx,j]
            scores[:,2*inv+swap]=(h[:,:,:2]==h[:,:,2:4]).sum((1,2))
    return now^(choose(scores,tie)//2)

def evaluate(folder,pair,nets):
    src=source(folder,pair)
    target=src['events'][:,:,K]
    diff=target[:,0]!=target[:,1]
    check=diff[:,1]&~diff[:,0]
    conflict=diff.sum(1)==1
    assert conflict.any()
    goal=np.where(check,target[:,0,0],1).astype('f')
    fee=np.where(check,.625,.125).astype('f')
    outside=np.where(check,.6875,.4375).astype('f')
    margins=payoff(src['pred'][:,:,K],goal,fee,outside)
    truths=np.sign(payoff(target,goal,fee,outside))
    rows=[];twins={}
    for name,route,signal,hide in cases(src,pair):
        h,m=inputs(src,route,signal,hide)
        act=route[:,K]
        truth=truths[I,act]
        correct=2*act+(act^src['identity'])
        w=h.copy();w[:,:,:,5]=0
        q=m.copy();q[:,:,1]=0
        cnt=counter(h,m,src['tie'])
        if name in ('paired_normal','dark_normal','sensor_only'):
            twins[name]=(h,m,act,[])
        twin=dict(paired_inverted='paired_normal',dark_inverted='dark_normal',controller_only='sensor_only').get(name)
        if twin:
            old,om,oa,_=twins[twin]
            assert np.array_equal(om,m) and np.array_equal(oa,1-act)
            assert np.array_equal(h[:,:,:,[0,1,4,5]],old[:,:,:,[0,1,4,5]])
            if twin!='paired_normal':assert np.array_equal(h,old)
        # Shared fixed features, independent weights for each fit.
        hx=nets[0][0].encode(h)
        wx=nets[0][1].encode(w)
        for rep,(adapt,blind,direct,frozen,prior) in enumerate(nets):
            def select(net,a,b):return choose(net.logits(net.encode(a),b),src['tie'])
            sel=choose(adapt.logits(hx,m),src['tie'])
            if name in twins:twins[name][3].append(sel)
            if twin and twin!='paired_normal':assert np.array_equal(sel,twins[twin][3][rep])
            baseline=choose(blind.logits(wx,q),src['tie'])
            previous=select(frozen,h,m)
            prior_pred=select(prior,h,m)
            directval=direct.logits(hx,m,margins).mean(1)
            def accuracy(vals):
                return (.5+.5*truth[conflict]*np.sign(vals[conflict])).mean()
            rows.append(dict(pair=pair+1,rep=rep,case=name,channel=(sel//2==act).mean(),
                joint=(sel==correct).mean(),prior=(prior_pred//2==act).mean(),blind=(baseline//2==act).mean(),frozen=(previous//2==act).mean(),
                cue=((m[:,0,0]!=m[:,0,1])==act).mean(),counter=(cnt==act).mean(),
                nconflict=conflict.sum(),decision=accuracy(margins[I,sel]),direct=accuracy(directval)))
    return rows

def report(folder):
    with zipfile.ZipFile('study321/checkpoint.zip') as ar, zipfile.ZipFile('study322/checkpoint.zip') as prev:
        nets=[(Interactions.load(folder/f'adapt{r}.npz'),Interactions.load(folder/f'blind{r}.npz'),
               Interactions.load(folder/f'direct{r}.npz',True),Temporal.load(BytesIO(ar.read(f'temporal{r}.npz'))),Temporal.load(BytesIO(prev.read(f'adapt{r}.npz'))))
              for r in range(REPS)]
    d=pd.DataFrame([r for pair in range(4,12) for r in evaluate(folder,pair,nets)])
    assert len(d)==384 and not d.duplicated(['pair','rep','case']).any()
    d.to_csv(folder/'raw.csv',index=False)
    pairs=d.groupby(['pair','case'],as_index=False).mean(numeric_only=True).drop(columns='rep')
    for tag,keys in [('balanced',['paired_normal','paired_inverted']),('blackout',['dark_normal','dark_inverted']),
                     ('ambiguous',['sensor_only','controller_only'])]:
        x=pairs[pairs['case'].isin(keys)].groupby('pair',as_index=False).mean(numeric_only=True)
        x['case']=tag
        if tag!='balanced':assert (x.channel==.5).all()
        pairs=pd.concat([pairs,x],ignore_index=True)
    for a in ('blind','frozen','counter','prior'):pairs['gain_'+a]=pairs.channel-pairs[a]
    pairs['gain_direct']=pairs.decision-pairs.direct
    pairs.to_csv(OUT/'pairs.csv',index=False)
    rows=[]
    for case,p in pairs.groupby('case'):
        assert len(p)==8
        for col in p.columns.drop(['pair','case']):
            mean=p[col].mean()
            w=p[col].sem()*t.ppf(.975,7)
            rows.append(dict(case=case,metric=col,mean=mean,lo=mean-w,hi=mean+w))
    df=pd.DataFrame(rows)
    df.to_csv(OUT/'summary.csv',index=False)
    tests=[]
    for tag,name,metric,threshold in [
        ('reliability','balanced','channel',.65),('reliability','balanced','joint',.55),
        ('reliability','balanced','gain_blind',.05),('reliability','balanced','gain_frozen',.05),
        ('reliability','random','channel',.60),('reliability','reversed8','channel',.55),
        ('reliability','balanced','gain_prior',.05),('specificity','balanced','gain_counter',0.),('specificity','balanced','gain_direct',0.)]:
        row=df[(df['case']==name)&(df.metric==metric)].iloc[0].to_dict()
        tests.append(dict(group=tag,**row,threshold=threshold,passed=int(row['lo']>threshold)))
    pd.DataFrame(tests).to_csv(OUT/'criteria.csv',index=False)
    with zipfile.ZipFile(OUT/'checkpoint.zip','w') as arch:
        for f in sorted(folder.iterdir()):
            if f.suffix in ('.npz','.txt','.csv') and f.name!='train.npz':
                arch.writestr(zipfile.ZipInfo(f.name),f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
if __name__=='__main__':
    folder=Path(sys.argv[1])
    if len(sys.argv)>2:fit(folder,int(sys.argv[2]))
    else:report(folder)
