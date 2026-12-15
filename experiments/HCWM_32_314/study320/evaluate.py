"""Locked tests on eight pairs unseen by both newly trained policies."""
import sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from study320.data import candidates, payoff, N, K, REPS
from study320.selector import Policy,choose

OUT=Path('study320')
def assess(folder,pair):
    evidence,pred,info=candidates(folder,pair)
    idx=np.arange(N);active=info['active'];correct=info['correct']
    events=info['events'];diff=events[:,0]!=events[:,1]
    # A query's goal can equal the common answer to isolate the check choice. The
    # assignment network never sees the goal, the payoff options or the conflict filter.
    which=diff[:,1]&~diff[:,0]
    g=np.where(which,events[:,0,0],1).astype('f')
    fee=np.where(which,.625,.125).astype('f')
    outside=np.where(which,.6875,.4375).astype('f')
    margins=payoff(pred,g,fee,outside)
    truth=np.sign(payoff(events,g,fee,outside)[idx,active])
    switches=info['switch']
    def score(v):return .5+.5*np.sign(v)*truth
    def act(c):return score(margins[idx,c])
    oracle=act(correct)
    policies=[(Policy.load(folder/f'selector{i}.npz'),Policy.load(folder/f'direct{i}.npz',True)) for i in range(REPS)]
    idrows=[];actionrows=[];curves=[]
    for noise in (0.,.20):
        hist,movement=evidence(noise)
        cue=(movement[:,0,0]!=movement[:,0,1]).astype(int)
        known=act(correct^((active^cue)*3))
        fixed=act(cue*3)
        random=act(cue*2+(cue^info['random']))
        shuffled=hist.copy()
        shuffled[:,:,:,2:4]=np.roll(hist[:,:,:,2:4],N//2,axis=0)
        for rep,(policy,direct) in enumerate(policies):
            base=dict(pair=pair+1,rep=rep,noise=noise)
                return choose(logits,info['tie'])
            def identified(logits):
                # Conditional assignment for the true channel, independent of routing mistakes.
                within=logits[idx,correct]-logits[idx,correct^1]
                return .5+.5*np.sign(within)
            for k in (0,1,4,16):
                h=hist[:,:,K-k:]
                logits=policy.logits(policy.encode(h),movement)
                choice=choose(logits,info['tie'])
                assignment=identified(logits)
                joint=choice==correct
                curves.append(dict(**base,history=k,assignment=assignment.mean(),joint=joint.mean()))
                if k==0:
                    assert np.all(assignment==.5)
                    zero=choice
            order=np.array([3,2,1,0])
            flip=policy.logits(policy.encode(hist[:,order]),movement[:,order])
            assert np.allclose(flip,logits[:,order],atol=1e-5)
            assert np.array_equal(order[choose(flip,info['tie'][:,order])],choice)
            shuffled_logits=policy.logits(policy.encode(shuffled),movement)
            replay=choose(shuffled_logits,info['tie'])
            shuffled_assignment=identified(shuffled_logits)
            replay_joint=(replay==correct).mean()
            idrows.append(dict(**base,n=N,assignment=assignment.mean(),channel=(choice//2==active).mean(),
                  joint=joint.mean(),switched_joint=joint[switches].mean(),fixed_map=(correct%2==active).mean(),
                  random_map=(correct%2==(active^info['random'])).mean(),zero_joint=(zero==correct).mean(),
                  shuffled_map=shuffled_assignment.mean(),shuffled_joint=replay_joint,
                  gain_zero=joint.mean()-(zero==correct).mean(),gain_shuffled=joint.mean()-replay_joint))
            direct_score=score(direct.logits(direct.encode(hist),movement,margins).mean(1))
            arms=dict(learned=act(choice),direct=direct_score,known=known,oracle=oracle,fixed=fixed,
                      random=random,zero=act(zero),shuffled=act(replay),wrong=act(choice^1))
            for task in (1,2):
                for j,event in enumerate(('answer','check')):
                    mask=(info['task']==task)&diff[:,j]&~diff[:,1-j]
                    sw=mask&switches
                    assert mask.sum()>=30 and sw.sum()>=30
                    r=dict(**base,task=task,event=event,n=mask.sum(),switch_n=sw.sum(),
                           immediate=arms['learned'][sw].mean(),joint=joint[mask].mean())
                    for name,v in arms.items():
                        r[name]=v[mask].mean()
                        if name!='learned':r['minus_'+name]=r['learned']-r[name]
                    actionrows.append(r)
    return idrows,actionrows,curves

def summarize(name,rows,keys,thresholds,folder):
    df=pd.DataFrame(rows)
    assert np.isfinite(df.drop(columns=['event'],errors='ignore').values).all()
    df.to_csv(folder/(name+'_replicates.csv'),index=False,float_format='%.10g')
    assert (df.groupby(['pair']+keys).size()==REPS).all()
    grouped=df.drop(columns='rep').groupby(['pair']+keys).mean().reset_index()
    grouped.to_csv(OUT/(name+'_pairs.csv'),index=False,float_format='%.10g')
    lines=[]
    for values,block in grouped.groupby(keys):
        if not isinstance(values,tuple):values=(values,)
        group=dict(zip(keys,values))
        assert len(block)==8
        for field in grouped.columns[1+len(keys):]:
            x=block[field];avg=x.mean();ci=t.ppf(.975,7)*x.sem()
            decision='descriptive'
            if field in thresholds and group['noise']==0:
                decision='pass' if avg-ci>thresholds[field] else 'fail'
            lines.append(dict(**group,metric=field,mean=avg,lower=avg-ci,upper=avg+ci,decision=decision))
    report=pd.DataFrame(lines)
    report.to_csv(OUT/(name+'_summary.csv'),index=False,float_format='%.10g')
    print(report.query("decision!='descriptive'").round(4).to_string(index=False))

def write_archive(folder):
    entries=sorted(p for p in folder.iterdir() if p.suffix in ('.npz','.txt','.csv') and p.name!='train.npz')
    assert len(entries)==REPS*4+3
    with zipfile.ZipFile(OUT/'checkpoint.zip','w') as archive:
        for p in entries:
            archive.writestr(zipfile.ZipInfo(p.name),p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)

if __name__=='__main__':
    folder=Path(sys.argv[1])
    sets=[[],[],[]]
    for pair in range(4,12):
        for target,rows in zip(sets,assess(folder,pair)):target.extend(rows)
    summarize('identification',sets[0],['noise'],dict(assignment=.80,joint=.80,gain_zero=.20,gain_shuffled=.15),folder)
    summarize('choices',sets[1],['noise','task','event'],dict(learned=.70,immediate=.70,minus_fixed=.05,minus_random=.05),folder)
    summarize('history',sets[2],['noise','history'],{},folder)
    write_archive(folder)
