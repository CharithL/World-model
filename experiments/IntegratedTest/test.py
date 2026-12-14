"""Context-dependent causal learning with masked cues and combinatorial action tests."""
import numpy as np, itertools as it, csv
from collections import defaultdict
N=6
I=np.eye(N)
D=np.array([a*I[i]+b*I[j] for i,j in it.combinations(range(N),2) for a,b in it.product([-1,1],repeat=2)])
def code(x,w):
    return ((x[:,None]-w)**2).sum(2).argmin(1)
def competitive(x,k):
    # Unsupervised farthest-point seeds then winner-only local updates
    w=x[:1].copy()
    for _ in range(k-1):
        dist=((x[:128,None]-w)**2).sum(2).min(1)
        w=np.vstack([w,x[dist.argmax()]])
    for v in x[:1200]:
        j=((w-v)**2).sum(1).argmin()
        w[j]+=.04*(v-w[j])
    return w
def cue(r,n,book,noise=.34):
    bits=r.integers(0,2,(n,2))
    return (np.repeat(2*bits-1,6,axis=1)*book+r.normal(0,noise,(n,12)),bits[:,0]^bits[:,1])
def episode(r,order,link,u,rule='flip',shared=None):
    h=np.empty_like(u)
    z=r.random(u.shape) if shared is None else shared
    for a,i in enumerate(order):
        if a==0:v=np.where(z[:,i]<.5,1.,-1.)
        else:
            b=link[i,order[a-1]]*h[:,order[a-1]]
            if rule=='flip':v=np.sign(b)*np.where(z[:,i]<(1+abs(b))/2,1.,-1.)
            else:v=np.where(z[:,i]<(1+b)/2,1.,-1.)
        h[:,i]=np.where(u[:,i]!=0,u[:,i],v)
    return h
def moments(x,u):
    return x.T@u/np.maximum(1,(u*u).sum(0))
def fit(t):
    w=np.zeros_like(t)
    for _ in range(14):
        w+=.55*(t-w@t)
        np.fill_diagonal(w,0)
        np.clip(w,-1,1,out=w)
    w[abs(w)<.34]=0
    return w
def remember(c,ticks=4):
    h=np.eye(c.max()+1)[c]
    for _ in range(ticks): h=.85*h
    return h.argmax(1)
def rollout(w,d):
    p=d.copy()
    for _ in range(N):
        p=np.where(d!=0,d,np.clip(p@w.T,-1,1))
    return p
def score(p,true):
    # Evaluate probability errors on every free target.
    # Also compare pairs of opposing settings of the SAME two actuators.
    mask=D==0
    mae=abs(p-true)[mask].mean()/2
    # Opposite signed actions are adjacent in reverse order within each group of 4.
    rev=np.arange(len(D)).reshape(-1,4)[:,::-1].flatten()
    delta=p-p[rev]
    actual=true-true[rev]
    ok=mask&(abs(actual)>1e-7)
    gain=(np.sign(delta[ok])*np.sign(actual[ok])).mean()/2+.5
    return mae,gain
def cf(r,order,link,w,kind):
    n=512
    z=r.random((n,N));u=np.zeros_like(z)
    old=episode(r,order,link,u,kind,z)
    i=r.integers(N,size=n);rows=np.arange(n);u[rows,i]=-old[rows,i]
    alt=episode(r,order,link,u,kind,z)
    # A fixed disturbance on a signed-copy link implies all descendants flip.
    reach=np.eye(N,dtype=bool)
    for _ in range(N):reach|=reach@(w!=0)
    pred=np.where(reach[:,i].T,-old,old)
    return (pred[u==0]==alt[u==0]).mean(),(old[u==0]==alt[u==0]).mean(),(pred[(old!=alt)&(u==0)]==alt[(old!=alt)&(u==0)]).mean(),(pred[(old==alt)&(u==0)]==alt[(old==alt)&(u==0)]).mean()
def run(seed):
    r=np.random.default_rng(seed)
    path=r.permutation(N)
    b=np.zeros((N,N));b[path[1:],path[:-1]]=r.choice([-1,1],N-1)*r.uniform(.65,.85,N-1)
    worlds=[(path,b),(path[::-1],b.T)]
    # Pair-wise equality of the passive joint laws, verified by enumeration.
    states=np.array(list(it.product([-1.,1.],repeat=N)))
    def law(w):return np.prod((1+states*(states@w.T))/2,axis=1)
    assert np.allclose(law(b),law(b.T)) and np.isclose(law(b).sum(),1)
    book=r.choice([-1,1],12)
    n=4096
    sensors,h=cue(r,n,book)
    proto=competitive(sensors,4)
    c=remember(code(sensors,proto))
    u=I[r.integers(N,size=n)]*r.choice([-1.,1.],(n,1))
    x=np.zeros_like(u)
    for j,world in enumerate(worlds):x[h==j]=episode(r,*world,u[h==j])
    t=[moments(x[c==a],u[c==a]) for a in range(4)]
    # Pool cue categories when action-effect signatures agree.
    def group(ts):
        out=[]
        for a in ts:
            near=np.array([np.mean((a-z)**2)<.06 for z in ts])
            ix=near[c]
            out.append(moments(x[ix],u[ix]))
        return out
    pooled=group(t)
    plain=moments(x,u)
    blind=[moments(x[c==j],np.roll(u[c==j],1,0)) for j in range(4)]
    methods={'integrated':pooled,'unpooled':t,'memory_erased':[plain]*4,'trace_shuffled':blind,
             'sum_effects':pooled,'passive_chance':[np.zeros_like(b)]*4}
    # Fresh sensory cues, evaluated against both graph orientations.
    test,y=cue(r,1200,book)
    ids=remember(code(test,proto))

    corrupt=remember(code(test+r.normal(0,1.35,test.shape),proto))
    for name,ts in list(methods.items())+[('noisy_cue',pooled)]:
        vals=[]
        for j,(order,w) in enumerate(worlds):
            expected=rollout(w,D)
            for a in range(4):
                freq=np.mean(((corrupt if name=='noisy_cue' else ids)==a)&(y==j))
                v=fit(ts[a])
                p=np.clip(D@ts[a].T,-1,1) if name=='sum_effects' else rollout(v,D)
                mae,choice=score(p,expected)
                edge=2*np.sum(w*v>0)/(5+np.sum(v!=0))
                vals.append(freq*np.array([mae,choice,edge,np.array_equal(np.sign(w),np.sign(v))]))
        yield [seed,name,*np.sum(vals,0)]
    # Cue withheld: use a learned model bank and only outcomes of active probes.
    bank=np.array([fit(z) for z in pooled])
    # choose actuator with strongest disagreement across predicted consequences
    singles=np.array([rollout(v,I) for v in bank])
    best=singles.var(0).sum(1).argmax()
    for strategy in ('passive','random','active'):
        for j,(order,w) in enumerate(worlds):
            count=160
            evid=np.zeros((count,4))
            metrics=np.array([score(rollout(v,D),rollout(w,D)) for v in bank])
            for step in range(1,9):
                index=r.integers(N,size=count) if strategy=='random' else np.full(count,best)
                act=I[index]*r.choice([-1.,1.],(count,1))
                if strategy=='passive':act[:]=0
                obs=episode(r,order,w,act)
                # likelihood excludes forced nodes
                for k,v in enumerate(bank):
                    prob=(1+obs*(obs@v.T))/2
                    evid[:,k]+=np.log(np.where(act==0,prob,1).clip(.0001,1)).sum(1)
                if step in [1,2,4,8]:
                    winner=evid.argmax(1)
                    yield [seed,strategy+str(step),*metrics[winner].mean(0),np.mean(np.all(np.sign(bank[winner])==np.sign(w),axis=(1,2))),0]
    # Separate same-episode counterfactual test. No noise variables given to learner.
    for kind in ['flip','threshold']:
        m=[]
        for j,(order,w) in enumerate(worlds):
            a=np.bincount(ids[y==j]).argmax()
            m.append(cf(r,order,w,fit(pooled[a]),kind))
        yield [seed,kind,*np.mean(m,axis=0)]
def main():
    rows=[z for seed in range(100) for z in run(seed)]
    groups=defaultdict(list)
    with open('hidden.csv','w') as f:
        wr=csv.writer(f);wr.writerow(['seed','strategy','steps','MAE','choice','correct_graph'])
        for st in ['passive','active','random']:
            for k in [1,2,4,8]:
                z=np.array([v[:3] for _,m,*v in rows if m==st+str(k)]).reshape(100,2,3).mean(1)
                print(st,k,z.mean(0))
                for seed,val in enumerate(z):wr.writerow([seed,st,k,*val])
    rows=[row for row in rows if not row[1][-1].isdigit()]
    with open('results.csv','w') as f:
        writer=csv.writer(f);writer.writerow(['seed','method','MAE','choice','signed_F1','exact'])
        for i,m,*z in rows:
            groups[m].append(z)
            if m not in ['flip','threshold']:writer.writerow([i,m,*z[:2],*(['',''] if m in ('sum_effects','passive_chance') else z[2:])])
    with open('counterfactual.csv','w') as f:
        writer=csv.writer(f);writer.writerow(['seed','disturbance','model_accuracy','unchanged_accuracy','changed_recall','unchanged_recall'])
        for i,m,*z in rows:
            if m in ['flip','threshold']:writer.writerow([i,m,*z])
    idx=np.random.default_rng(123).integers(100,size=(5000,100))
    for name,a in groups.items():print(name,np.round(np.mean(a,0),5))
    for name in ['sum_effects','unpooled','memory_erased']:
        gain=np.array(groups[name])[:,0]-np.array(groups['integrated'])[:,0]
        print(name,'mae reduction',gain.mean(),np.percentile(gain[idx].mean(1),[2.5,97.5]))
if __name__=='__main__':main()
