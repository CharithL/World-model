"""Frozen analysis of channel persistence and concealed switches."""
import sys,zipfile
from pathlib import Path
from io import BytesIO
import numpy as np
import pandas as pd
from scipy.stats import t
from study321.data import N,K,REPS,source,inputs,pm,payoff
from study321.policy import Temporal
from study320.selector import Policy,choose

OUT=Path('study321')
I=np.arange(N)
def load(folder):
    with zipfile.ZipFile('study320/checkpoint.zip') as z:
        return [(Temporal.load(folder/f'temporal{r}.npz'),
                 Temporal.load(folder/f'direct{r}.npz',True),
                 Policy.load(BytesIO(z.read(f'selector{r}.npz')))) for r in range(REPS)]

def conditions(src):
    route=src['routes']
    signal=src['cmd']*(-pm(route))
    yield 'clean',route,signal,0
    yield 'noise20',route,np.where(src['draw']<.2,-signal,signal),0
    wrong=signal.copy();wrong[:,-1]*=-1
    yield 'reversed_now',route,wrong,0
    for count in (1,5,9,17):
        obs=signal.copy();obs[:,-count:]=0
        yield f'missing{count}',route,obs,0
        if count>1:yield f'blackout{count}',route,obs,count-1
    # Last clean observation at t=7. Compare paired paths on the SAME world.
    prefix=signal.copy();prefix[:,8:]=0
    stable=route.copy();stable[:,8:]=route[:,7:8]
    yield 'stay',stable,prefix,0
    yield 'stay_dark',stable,prefix,8
    for lag in (0,1,2,4,8):
        alt=stable.copy();alt[:,K-lag:]=1-alt[:,K-lag:]
        yield f'switch{lag}',alt,prefix,0
        if lag==8:yield 'switch_dark',alt,prefix,8

def evaluate(folder,pair,policies):
    src=source(folder,pair)
    target=src['events'][:,:,K]
    diff=target[:,0]!=target[:,1]
    check=diff[:,1]&~diff[:,0]
    goal=np.where(check,target[:,0,0],1).astype('f')
    fee=np.where(check,.625,.125).astype('f')
    outside=np.where(check,.6875,.4375).astype('f')
    margins=payoff(src['pred'][:,:,K],goal,fee,outside)
    truths=np.sign(payoff(target,goal,fee,outside))
    idrows=[];decrows=[]
    twins={}
    for name,route,signal,hide in conditions(src):
        hist,move=inputs(src,route,signal,hide)
        active=route[:,K];last=route[:,K-1];sw=active!=last
        correct=2*active+(active^src['identity'])
        truth=truths[I,active]
        if name in ('stay','stay_dark'):
            twins[name]=(hist.copy(),move.copy(),[])
        twin={'switch0':'stay','switch_dark':'stay_dark'}.get(name)
        if twin:
            assert np.array_equal(hist,twins[twin][0]) and np.array_equal(move,twins[twin][1])
        def accuracy(v):return .5+.5*truth*np.sign(v)
        cue=(src['cmd']!=signal).astype(int)
        present=signal!=0
        pos=K-np.argmax(present[:,::-1],axis=1)
        lastcue=np.where(present.any(1),cue[I,pos]==active,.5)
        current=np.where(present[:,-1],cue[:,-1]==active,.5)
        for rep,(new,direct,old) in enumerate(policies):
            base=dict(pair=pair+1,rep=rep,condition=name)
            logit=new.logits(new.encode(hist),move)
            selected=choose(logit,src['tie'])
            pred=selected//2
            hits=(pred==active).astype('f')
            joint=(selected==correct)
            if name in twins:twins[name][2].append(pred.copy())
            if twin:assert np.array_equal(pred,twins[twin][2][rep])
            older=choose(old.logits(old.encode(hist),move),src['tie'])
            mr=logit[I,correct]-logit[I,correct^1]
            known=2*pred+(pred^src['identity']) # only the map assignment is supplied
            channel=hits.mean()
            metrics=dict(channel=channel,joint=joint.mean(),map_given_channel=(.5+.5*np.sign(mr)).mean(),
                         old_channel=(older//2==active).mean(),old_joint=(older==correct).mean(),
                         cue=current.mean(),lastcue=lastcue.mean(),
                         gain_old=channel-(older//2==active).mean(),gain_cue=channel-current.mean())
            if name in ('clean','noise20','reversed_now','missing1','missing5','missing9','missing17','blackout5','blackout9','blackout17'):
                metrics.update(stable=hits[~sw].mean(),switched=hits[sw].mean(),
                               switch_n=sw.sum(),stable_n=(~sw).sum())
            if name in ('missing1','missing9','missing17'):
                rev=choose(new.logits(new.encode(hist[:,:,::-1]),move),src['tie'])
                metrics.update(reverse_channel=(rev//2==active).mean(),
                               order_gain=channel-(rev//2==active).mean())
            idrows.append(dict(**base,**metrics))
            if name not in ('clean','noise20','missing1','missing9','missing17','blackout9','blackout17'):continue
            dv=direct.logits(direct.encode(hist),move,margins).mean(1)
            arms=dict(learned=accuracy(margins[I,selected]),direct=accuracy(dv),
                      old=accuracy(margins[I,older]),known_map=accuracy(margins[I,known]),
                      oracle=accuracy(margins[I,correct]))
            for task in [1,2]:
                for j,event in enumerate(['answer','check']):
                    pick=(src['task']==task)&diff[:,j]&~diff[:,1-j]
                    assert pick.sum()>=30 and (pick&sw).sum()>=30
                    row=dict(**base,task=task,event=event,n=pick.sum(),switch_n=(pick&sw).sum())
                    for tag,v in arms.items():row[tag]=v[pick].mean()
                    row.update(gain_direct=row['learned']-row['direct'],gain_old=row['learned']-row['old'],
                               immediate=arms['learned'][pick&sw].mean())
                    decrows.append(row)
    return idrows,decrows

def summarize(name,rows,keys,folder):
    raw=pd.DataFrame(rows)
    assert not raw.duplicated(['pair','rep']+keys).any()
    assert (raw.groupby(['pair']+keys).size()==REPS).all()
    raw.to_csv(folder/(name+'_replicates.csv'),index=False,float_format='%.10g')
    pairs=raw.drop(columns='rep').groupby(['pair']+keys).mean().reset_index()
    pairs.to_csv(OUT/(name+'_pairs.csv'),index=False,float_format='%.10g')
    result=[]
    for values,block in pairs.groupby(keys):
        if not isinstance(values,tuple):values=(values,)
        assert len(block)==8
        for k in block.columns[1+len(keys):]:
            if block[k].isna().all():continue
            assert np.isfinite(block[k]).all()
            v=block[k];m=v.mean();w=t.ppf(.975,7)*v.sem()
            result.append(dict(**dict(zip(keys,values)),metric=k,mean=m,lower=m-w,upper=m+w))
    report=pd.DataFrame(result)
    report.to_csv(OUT/(name+'_summary.csv'),index=False,float_format='%.10g')
    return pairs

def decisions(pairs):
    indexed=pairs.set_index(['condition','pair'])
    def get(label,metric='channel'):return indexed.loc[label][metric].sort_index()
    for s,twin in [('stay','switch0'),('stay_dark','switch_dark')]:
        assert np.allclose(get(s)+get(twin),1)
    tests=[
      ('clean_joint',get('clean','joint'),.90),
      ('one_missing',get('missing1'),.65),
      ('nine_missing',get('missing9'),.55),
      ('nine_joint',get('missing9','joint'),.50),
      ('nine_vs_frozen',get('missing9','gain_old'),.03),
      ('nine_vs_reversed',get('missing9','order_gain'),.03),
      ('stable_through_gap',get('stay'),.60),
      ('recovery_after_eight',get('switch8'),.60),
      ('recovery_gain',get('switch8')-get('switch0'),.20),
      ('absent_all_movements',get('missing17'),.55),
      ('absent_joint',get('missing17','joint'),.50),
      ('absent_vs_blackout',get('missing17')-get('blackout17'),.05)]
    lines=[]
    for label,values,threshold in tests:
        avg=values.mean();w=t.ppf(.975,7)*values.sem()
        lines.append(dict(test=label,mean=avg,lower=avg-w,upper=avg+w,threshold=threshold,
                          passed=bool(avg-w>threshold)))
    d=pd.DataFrame(lines)
    print(d.round(4).to_string(index=False))
    d.to_csv(OUT/'criteria.csv',index=False,float_format='%.10g')
    print(pairs.groupby('condition')[['channel','joint','old_channel','lastcue','stable','switched']].mean().round(4))

if __name__=='__main__':
    folder=Path(sys.argv[1])
    policies=load(folder)
    a=[];b=[]
    for pair in range(4,12):
        ids,acts=evaluate(folder,pair,policies)
        a.extend(ids);b.extend(acts)
    decisions(summarize('identity',a,['condition'],folder))
    summarize('choices',b,['condition','task','event'],folder)
    items=sorted(p for p in folder.iterdir() if p.suffix in ('.npz','.txt','.csv') and p.name!='train.npz')
    assert len(items)==18
    with zipfile.ZipFile(OUT/'checkpoint.zip','w') as z:
        for p in items:z.writestr(zipfile.ZipInfo(p.name),p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
