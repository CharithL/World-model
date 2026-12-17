"""HCWM E-L. Two-step RNN, held reader assignments and causal interventions."""
import csv
import hashlib
import sys
from itertools import product
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

D=32
SEEDS=range(500,516)
BANK=np.array(list(product(range(4),repeat=4)))
EYE=np.eye(4)


def rng(seed,role):
    return np.random.default_rng([34512,seed,role])


ORDER=rng(0,0).permutation(256)
TRAIN=ORDER[64:]
TEST=ORDER[:64]


def address(a,m):
    t=np.arange(len(m))
    return a[t,m//2],a[t,2+m%2]


def reader(a,m):
    u,v=address(a,m)
    return u^v


def batch(a,e,w,m):
    x=EYE[np.column_stack((a,e))].reshape(len(w),32)
    z=np.column_stack((EYE[w//2,:2],EYE[w%2,:2],EYE[m//2,:2],EYE[m%2,:2]))
    y=np.column_stack((EYE[w],EYE[reader(a,m)]))
    return x,z,y


def initial(g):
    def mat(u,v):
        return g.normal(0,(2/(u+v))**.5,(u,v))
    return dict(X=mat(32,D),Z=mat(8,D),R=mat(D,D),b=np.zeros(D),
                O=mat(D,8),c=np.zeros(8))


def encode(p,x):
    return np.tanh(x@p['X']+p['b'])


def final(p,h,z):
    return np.tanh(h@p['R']+z@p['Z']+p['b'])


def lossgrad(p,x,z,y):
    h=encode(p,x)
    f=final(p,h,z)
    l=(f@p['O']+p['c']).reshape(len(x),2,4)
    l-=l.max(2,keepdims=True)
    q=np.exp(l);q/=q.sum(2,keepdims=True)
    q=q.reshape(len(x),8)
    loss=-(y*np.log(q)).sum()/len(x)
    d=(q-y)/len(x)
    df=(d@p['O'].T)*(1-f*f)
    dh=(df@p['R'].T)*(1-h*h)
    return loss,dict(X=x.T@dh,Z=z.T@df,R=h.T@df,b=(df+dh).sum(0),
                     O=f.T@d,c=d.sum(0))


def gradient_check():
    g=rng(999,0);p=initial(g);a=BANK[TRAIN[:7]]
    args=batch(a,a[::-1],np.arange(7)%4,np.arange(7)//2)
    _,grad=lossgrad(p,*args)
    for k in p:
        for ix in g.choice(p[k].size,5,replace=False):
            v=p[k].flat[ix]
            p[k].flat[ix]=v+1e-5
            hi=lossgrad(p,*args)[0]
            p[k].flat[ix]=v-1e-5
            lo=lossgrad(p,*args)[0]
            p[k].flat[ix]=v
            assert abs((hi-lo)/2e-5-grad[k].flat[ix])<1e-6


def train(seed):
    p=initial(rng(seed,1));g=rng(seed,2)
    mt={k:np.zeros_like(v) for k,v in p.items()}
    vt={k:np.zeros_like(v) for k,v in p.items()}
    stats=np.zeros((4,4,4),int);wins=stats.copy();counts=stats.copy()
    flat=np.zeros((256,4,4),int);trace=[]
    for i in range(1,1501):
        ids=g.choice(TRAIN,128)
        a=BANK[ids];e=BANK[g.integers(256,size=128)]
        w,m,pick=g.integers(4,size=(3,128))
        u,v=address(a,m);y=reader(a,m)
        np.add.at(stats,(u,v,y),1);np.add.at(flat,(ids,m,y),1)
        np.add.at(counts,(u,v,pick),1);np.add.at(wins,(u,v,pick),(pick==y).astype(int))
        loss,grad=lossgrad(p,*batch(a,e,w,m))
        if i==1 or i%100==0:
            trace.append(dict(seed=seed,step=i,loss=loss))
        for k in p:
            mt[k]=.9*mt[k]+.1*grad[k]
            vt[k]=.999*vt[k]+.001*grad[k]**2
            rate=.006 if i<=1200 else .0015
            p[k]-=rate*(mt[k]/(1-.9**i))/(np.sqrt(vt[k]/(1-.999**i))+1e-8)
    assert all(np.isfinite(v).all() for v in p.values())
    return p,trace,dict(factor=stats.argmax(2),reward=(wins/np.maximum(counts,1)).argmax(2),
                        flat=flat.argmax(2),counts=counts,wins=wins,stats=stats)


def eval_panel(seed,p,tables,ids,g):
    b,w,m,j=np.indices((len(ids),4,4,8)).reshape(4,-1)
    ix=ids[b];a=BANK[ix];e=BANK[g.integers(256,size=(len(ids),8))[b,j]]
    y=reader(a,m)
    outputs=np.stack([reader(a,0*m+k) for k in range(4)],axis=1)
    collision=(np.diff(np.sort(outputs,axis=1),axis=1)==0).any(1)
    def predict(h,w,m):
        z=batch(a,e,w,m)[1]
        logits=final(p,h,z)@p['O']+p['c']
        return logits[:,:4].argmax(1),logits[:,4:].argmax(1)
    def pair(h,w,m,truth):
        u,v=predict(h,w,m)
        return (u==w)&(v==truth)
    def state(a,e):
        return encode(p,batch(a,e,w,m)[0])
    h=state(a,e);u,v=predict(h,w,m)
    a2=a.copy();a2[:,:2]^=1
    e2=e.copy();e2[:,:2]^=1
    du,dv=predict(state(a2,e),w,m)
    eu,ev=predict(state(a,e2),w,m)
    zu,zv=predict(h*0,w,m)
    cf=predict(h,w,w)[1];should=reader(a,w)!=y;write=v!=cf
    regret=np.where(should&~write,.75,np.where(~should&write,.25,0.))
    f=tables['factor']
    missing=(EYE[a].sum(1)==0).argmax(1)
    d=dict(world=u==w,reader=v==y,joint=(u==w)&(v==y),
           blind=EYE[outputs].sum(1).argmax(1)==y,
           elimination=missing==y,copy=m==y,world_copy=w==y,
           flat=tables['flat'][ix,m]==y,wrong_bank=f[address(e,m)]==y,
           factor=f[address(a,m)]==y,reward=tables['reward'][address(a,m)]==y,
           factor_donor=f[address(a2,m)]==reader(a2,m),
           edit_m=pair(h,w,m^1,reader(a,m^1)),edit_w=pair(h,w^1,m,y),
           donor=(du==w)&(dv==reader(a2,m)),donor_change=dv!=v,
           external=(eu==u)&(ev==v),zero_world=zu==w,zero_reader=zv==y,
           repair=should==write,regret=regret)
    records=[]
    for panel,mask in [('all',m>=0),('never',m!=w),('collision',collision),('bijective',~collision)]:
        assert mask.any()
        records.append(dict(seed=seed,panel=panel,n=int(mask.sum()),
                            **{k:float(x[mask].mean()) for k,x in d.items()}))
    return records


def run(seed):
    p,trace,tables=train(seed)
    held=eval_panel(seed,p,tables,TEST,rng(seed,3))
    familiar=eval_panel(seed,p,tables,TRAIN,rng(seed,4))[0]
    familiar['panel']='familiar'
    a,b,c,d=held
    checks=[a['joint']>=.90,b['joint']>=.90,c['joint']>=.90,d['joint']>=.90,
            a['world']>=.98,a['reader']-a['blind']>=.15,
            a['reader']-a['elimination']>=.30,a['reader']-a['wrong_bank']>=.30,
            min(a['edit_m'],a['edit_w'])>=.90,a['donor']>=.90 and a['donor_change']>=.90,
            a['external']>=.95,a['reader']-a['zero_reader']>=.30 and a['zero_world']>=.95,
            a['repair']>=.90 and a['regret']<=.05,
            a['factor']>=.99,a['reward']>=.99,a['factor_donor']>=.99]
    params=[dict(key=k,shape=' '.join(map(str,v.shape)),values=' '.join(map(str,v.ravel())))
            for k,v in {**p,**tables}.items()]
    return held+[familiar],trace,checks,params


def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)


def main(out,workers):
    out.mkdir(parents=True,exist_ok=False)
    gradient_check()
    print('gradient check passed')
    save(out/'split.csv',[dict(assignment=i,bank=' '.join(map(str,b)),
          split='test' if i in TEST else 'training') for i,b in enumerate(BANK)])
    rows=[];trace=[];tests=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for seed,(data,loss,check,params) in zip(SEEDS,pool.map(run,SEEDS)):
            print('seed',seed,'held',data[0]['joint'],'familiar',data[-1]['joint'])
            rows.extend(data);trace.extend(loss);tests.append(check)
            save(out/f'weights{seed}.csv',params)
            save(out/'scores.csv',rows);save(out/'trace.csv',trace)
    labels='joint never collision bijection world blind_gain elimination_gain external_gain edits donor spare_external erasure repair factor reward factor_donor'.split()
    scores=[]
    for j,name in enumerate(labels):
        need=12 if j<13 else 16
        n=int(np.sum(np.array(tests)[:,j]))
        decision='PASS' if n>=need else 'FAIL'
        scores.append(dict(id=j+1,criterion=name,passed=n,required=need,decision=decision))
        print(j+1,name,n,decision)
    save(out/'checks.csv',scores)
    summary=[]
    for panel in ['all','never','collision','bijective','familiar']:
        group=[r for r in rows if r['panel']==panel]
        summary.append(dict(panel=panel,**{k:np.mean([r[k] for r in group])
              for k in rows[0] if k not in ('panel','seed')}))
    save(out/'summary.csv',summary)
    with (out/'manifest.sha256').open('w') as f:
        for path in sorted(out.glob('*.csv')):
            print(hashlib.sha256(path.read_bytes()).hexdigest(),' '+path.name,file=f)
    print('manifest',hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]),int(sys.argv[2]))
