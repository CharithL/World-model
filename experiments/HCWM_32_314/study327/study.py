"""Evolve the mixing rule by survival alone, then evaluate the frozen populations."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys,zipfile
import numpy as np
import pandas as pd
from scipy.stats import t
from study325.data import subset,accuracy,N,I
from study326.study import sample,basis,channel_values,counter,mix

P,G,S,STEPS=32,48,8,32
MODES=('ordinary','placebo','targeted')
MEMORY=('original','records')
ENDPOINTS=('majority_answer','majority_check','parity_answer','parity_check')

def read_panel(folder,pair,model):
    obs,y,partner,task,rng,route,record=sample(folder,pair,3930000)
    x=basis(obs,record)
    assert x.shape==(N,414) and np.isfinite(x).all()
    vals=channel_values(model,obs)
    # Each condition can anticipate both channels. Realized outcomes stay in the simulator.
    pred=vals[:,:,0]-vals[:,:,1]
    outcome=np.zeros((N,4,2),bool)
    disagree=np.zeros((N,4),bool)
    rows=[]
    for i in range(4):
        e=i//2
        sign=2*(i%2)-1
        margin=pred[:,:,0]+sign*pred[:,:,e+1]
        tie=rng.integers(2,size=(N,1))
        option=np.where(margin==0,tie,margin<0).astype(int)
        outcome[:,i]=y[I[:,None],option,e]==sign
        disagree[:,i]=(y[:,0,e]!=y[:,1,e])&(y[:,0,e]==partner[:,1,e])&(y[:,1,e]==partner[:,0,e])
    return dict(x=x,task=task.astype(int),success=outcome,opposite=disagree), (y,partner,vals,route[:,-1],counter(obs,record))

def schedule(panel,rng,lives):
    j=rng.integers(len(panel['x']),size=lives*STEPS)
    event=rng.integers(4,size=len(j))
    hit=panel['success'][j,event]
    flag=panel['opposite'][j,event]
    shuffled=flag.copy()
    key=panel['task'][j]*4+event
    for label in np.unique(key):
        ix=key==label
        shuffled[ix]=rng.permutation(flag[ix])
        assert shuffled[ix].sum()==flag[ix].sum()
    return j,hit,(np.zeros_like(flag),shuffled,flag)

def survival(select,hit,danger):
    ok=np.where(select,hit[:,0,None],hit[:,1,None])
    change=np.where(ok,1,-3-8*danger[:,None])
    energy=24+change.reshape(-1,STEPS,ok.shape[1]).cumsum(1)
    # First depleted step is counted. A surviving life receives the 32-step cap.
    exhausted=energy<=0
    return np.where(exhausted.any(1),exhausted.argmax(1)+1,STEPS).mean(0)

def evolve(job):
    folder,seed=job
    panel={k:np.load(folder/f'{k}.npy',mmap_mode='r') for k in ('x','task','success','opposite')}
    rng=np.random.default_rng(3950000+seed)
    start=rng.standard_normal((414,P),dtype='f')
    genes=np.tile(start[None,None],(2,3,1,1))
    history=np.empty((G,2,3,P))
    chosen=np.empty((2,3,414),'f')
    for gen in range(G):
        ix,hit,risks=schedule(panel,rng,64)
        batch=panel['x'][ix]
        ties=rng.random(P)
        noise=rng.standard_normal((414,P),dtype='f')*.4
        noise*=rng.random((414,P))<.15
        noise[:,::4]=0
        for mem,width in enumerate((324,414)):
            for mode,flags in enumerate(risks):
                pop=genes[mem,mode]
                decisions=(batch[:,:width]@pop[:width])>=0
                f=survival(decisions,hit,flags)
                history[gen,mem,mode]=f
                elite=np.lexsort((ties,-f))[:8]
                if gen==G-1:
                    chosen[mem,mode]=pop[:,elite[0]]
                else:
                    genes[mem,mode]=pop[:,np.repeat(elite,4)]+noise
    np.savez_compressed(folder/f'seed{seed}.npz',initial=start,fitness=history,final=genes,chosen=chosen)

def evaluate(folder,pair,model,scale,seeds):
    panel,(y,other,vals,active,count)=read_panel(folder,pair,model)
    assert np.isin(panel['task'],[1,2]).all()
    x=panel['x']/scale
    ix,hit,risks=schedule(panel,np.random.default_rng(3960000+pair),512)
    rows=[]
    for mem,width in enumerate((324,414)):
        for seed,(init,w) in enumerate(seeds):
            weights=np.column_stack([init,w[mem].T])
            pred=np.where(x[:,:width]@weights[:width]>=0,1.,-1.)
            # Resolve identification ties in the fixed counter by a common seeded coin.
            coin=np.random.default_rng(3970000+pair).choice([-1.,1.],size=N)
            rules=dict(zip(('initial',*MODES),pred.T))
            rules.update(counter=np.where(count==0,coin,count),known=1-2*active)
            for name,g in rules.items():
                selected=(g[ix]>=0)[:,None]
                s=mix(vals,g)
                row=dict(pair=pair+1,seed=seed,memory=MEMORY[mem],selection=name,
                         identity=((g>0)==(active==0)).mean(),
                         life=survival(selected,hit,risks[0])[0],
                         target_life=survival(selected,hit,risks[2])[0])
                for k,endpoint in enumerate(ENDPOINTS):
                    _,opp=subset(y,other,panel['task'],1+k//2,k%2)
                    row[endpoint]=accuracy(s,y,k%2)[opp].mean()
                    row[endpoint+'_n']=int(opp.sum())
                row['macro']=np.mean([row[k] for k in ENDPOINTS])
                rows.append(row)
    return rows

def report(df,out):
    assert len(df)==8*8*2*6 and not df.duplicated(['pair','seed','memory','selection']).any()
    df.to_csv(out/'scores.csv',index=False)
    cols=['identity','life','target_life','macro',*ENDPOINTS]
    df.groupby(['memory','selection'])[cols].mean().to_csv(out/'summary.csv')
    contrasts=[]
    for mem,block in df.groupby('memory'):
        arms={name:b.set_index(['seed','pair']).sort_index()[cols] for name,b in block.groupby('selection')}
        for base in ('ordinary','placebo','initial','counter','known'):
            delta=arms['targeted']-arms[base]
            for unit in ('pair','seed'):
                group=delta.groupby(level=unit).mean()
                assert len(group)==8
                for metric in cols:
                    avg=group[metric].mean();ci=group[metric].sem()*t.ppf(.975,7)
                    contrasts.append(dict(memory=mem,subtract=base,unit=unit,metric=metric,delta=avg,lo=avg-ci,hi=avg+ci))
    d=pd.DataFrame(contrasts)
    d.to_csv(out/'contrasts.csv',index=False)
    tests=[]
    for r in contrasts:
        key=r['metric'];base=r['subtract']
        if base in ('ordinary','placebo') and key in ('macro','target_life'):
            how='lo';threshold=.02 if key=='macro' else 0.
        elif base=='initial' and key=='macro':
            how='lo';threshold=0.
        elif base=='placebo' and key in ENDPOINTS and r['unit']=='pair':
            how='delta';threshold=0.
        else:continue
        tests.append(dict(**r,statistic=how,threshold=threshold,passed=int(r[how]>threshold)))
    assert len(tests)==28
    pd.DataFrame(tests).to_csv(out/'criteria.csv',index=False)

def main(folder,out,jobs):
    # No previously trained routing coefficients are loaded.
    with np.load('study326/results/models.npz') as archive:
        model=[archive[f'base{j}'] for j in range(3)]
    panels=[read_panel(folder,pair,model)[0] for pair in range(4)]
    train={k:np.concatenate([b[k] for b in panels]) for k in panels[0]}
    assert np.isin(train['task'],[0,3,4]).all()
    scale=np.sqrt((train['x']**2).mean(0)).clip(1.e-5)
    train['x']/=scale
    for k,v in train.items():np.save(folder/f'{k}.npy',v)
    del panels,train
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(evolve,[(folder,seed) for seed in range(S)]))
    seeds=[]
    np.save(folder/'scale.npy',scale)
    records=[]
    with zipfile.ZipFile(out/'populations.zip','w') as pack:
        for name in ['scale.npy']+[f'seed{s}.npz' for s in range(S)]:
            pack.writestr(zipfile.ZipInfo(name),(folder/name).read_bytes())
        for seed in range(S):
            with np.load(folder/f'seed{seed}.npz') as a:
                seeds.append((a['initial'][:,0],a['chosen']))
                f=a['fitness']
                assert f.min()>=1 and f.max()<=STEPS
                for mem,m in enumerate(MEMORY):
                    for mode,k in enumerate(MODES):
                        for g in range(G):
                            row=f[g,mem,mode]
                            records.append((seed,m,k,g+1,row.mean(),row.max()))
    pd.DataFrame(records,columns=['seed','memory','selection','generation','mean_life','best_life']).to_csv(out/'generations.csv',index=False)
    df=pd.DataFrame([row for p in range(4,12) for row in evaluate(folder,p,model,scale,seeds)])
    report(df,out)
    print((out/'summary.csv').read_text())

if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
