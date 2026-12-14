"""HCWM 0.7 — learner above the simulator boundary sees only sensory and motor arrays."""
import numpy as np,itertools as it,csv
from collections import defaultdict
from scipy.optimize import linear_sum_assignment
def learn(x,a,method):
    # For each motor, fit a readout predicting command polarity from resulting receptors.
    # Batch delta rule, accumulating local error x receptor products.
    n,p=x.shape
    codes=[]; ids=[]
    for j in range(a.shape[1]):
        mask=a[:,j]!=0
        r=x[mask];v=a[mask,j];m=int(.75*len(v))
        g=r[:m].T@r[:m]/m; b=r[:m].T@v[:m]/m
        w=np.zeros(p)
        if method=='coactivity':w=b
        else:
            step=.9/(np.linalg.eigvalsh(g)[-1]+.005)
            for _ in range(180):w+=step*(b-g@w-.005*w)
        if (np.sign(r[m:]@w)==v[m:]).mean()>=.78:
            ids.append(j);codes.append(w)
    if not ids: return np.zeros((n,0)),np.zeros((p,0)),np.zeros((a.shape[1],0))
    codes=np.array(codes).T
    z=np.sign(x@codes)
    # Collapse redundant motors including opposite polarity aliases.
    reps=[];alias=np.zeros((a.shape[1],len(ids)))
    for i,j in enumerate(ids):
        c=z[:,reps].T@z[:,i]/n
        if len(c) and max(abs(c))>.86:
            k=np.argmax(abs(c));alias[j,k]=np.sign(c[k])
        else:
            alias[j,len(reps)]=1;reps.append(i)
    h=alias[ids,:len(reps)]
    enc=codes@h/np.sum(abs(h),0)
    return np.sign(x@enc),enc,alias[:,:len(reps)]
def model(z,u,x):
    t=z.T@u/np.maximum((u*u).sum(0),1)
    w=np.zeros_like(t)
    for _ in range(16):
        w+=.55*(t-w@t)
        np.fill_diagonal(w,0)
        np.clip(w,-1,1,out=w)
    w[abs(w)<.28]=0
    decode=np.linalg.lstsq(z,x,rcond=None)[0]
    return w,decode
def rollout(w,u):
    x=u.copy()
    for _ in range(len(w)):x=np.where(u!=0,u,np.clip(x@w.T,-1,1))
    return x
# ------------------ simulator and post-training evaluation only ------------------
def run(seed):
    r=np.random.default_rng(seed);k=4+seed%5
    order=r.permutation(k);w=np.zeros((k,k))
    for i in range(1,k):
        par=r.choice(order[:i],1 if i==1 or r.random()<.6 else 2,replace=False)
        w[order[i],par]=r.choice([-1.,1.],len(par))*.76/len(par)
    motor=np.zeros((16,k))
    ix=np.r_[np.arange(k),r.integers(k,size=13-k)]
    motor[np.arange(13),ix]=r.choice([-1,1],13)
    motor=r.permutation(motor)
    # Dense, generally nonorthogonal receptor mixing. Three nuisance sources.
    mix=r.normal(size=(k+3,36));mix/=np.linalg.norm(mix,axis=1,keepdims=True)
    poly=r.normal(size=(k,36));poly/=np.linalg.norm(poly,axis=1,keepdims=True)
    def draw(u):
        s=np.zeros_like(u)
        for j in order:
            y=np.where(2*r.random(len(u))-1<s@w[j],1.,-1.)
            s[:,j]=np.where(u[:,j],u[:,j],y)
        return s
    n=8192
    a=np.eye(16)[r.integers(16,size=n)]*r.choice([-1,1],(n,1))
    # All unseen pairs operating on distinct factors. No learner sees this filter.
    d=np.array([b*np.eye(16)[i]+c*np.eye(16)[j] for i,j in it.combinations(range(16),2)
                if np.count_nonzero(motor[i]+motor[j])==2 for b,c in it.product([-1,1],repeat=2)])
    # Exact expected receptor vector via enumeration, including nonlinear transforms.
    states=np.array(list(it.product([-1.,1.],repeat=k)))
    def meanlaw(forced):
        mass=np.ones((len(forced),len(states)))
        for j in range(k):
            v=forced[:,j,None]
            mass*=np.where(v!=0,states[:,j]==v,(1+states[:,j]*(states@w[j]))/2)
        assert np.allclose(mass.sum(1),1)
        return mass
    mass=meanlaw(d@motor)
    assert np.allclose(mass@states,rollout(w,d@motor))
    s=draw(a@motor);test=draw(np.zeros((1024,k)))
    nuisance=r.normal(size=(n+len(test),3))@mix[k:]
    noise=r.normal(size=nuisance.shape)
    both=np.vstack([s,test])
    for cond in ['normal','noise','nonlinear','parity','missing']:
        def signal(y):
            h=(y*np.roll(y,1,1))@poly
            return h if cond=='parity' else y@mix[:k]+(.65*h if cond=='nonlinear' else 0)
        theta=motor.copy()
        if cond=='missing':
            theta[:,0]=0
            both[:n]=draw(a@theta)
        raw=signal(both)+nuisance+noise*(.35 if cond=='noise' else .1)
        x=raw[:n]; xt=raw[n:]
        queries=d if cond!='missing' else d[np.count_nonzero(d@theta,axis=1)==2]
        target=(mass if cond!='missing' else meanlaw(queries@theta))@signal(states)
        norm=np.mean(target**2)**.5
        # direct linear predictor of receptor means
        naive=queries@np.linalg.lstsq(a,x,rcond=None)[0]
        for method in (['delta','coactivity','shuffled'] if cond=='normal' else ['delta']):
            trace=a if method!='shuffled' else np.roll(a,1,0)
            z,enc,mapping=learn(x,trace,method)
            adj,decoder=model(z,trace@mapping,x)
            pred=rollout(adj,queries@mapping)@decoder
            # Match signs and unit order using independent passive examples for scoring only.
            corr=np.sign(xt@enc).T@test/len(test)
            i,j=linear_sum_assignment(-abs(corr))
            polarity=np.sign(corr[i,j])
            score=abs(corr[i,j])
            aligned=np.zeros_like(w)
            aligned[np.ix_(j,j)]=adj[np.ix_(i,i)]*np.outer(polarity,polarity)
            f1=2*np.sum(aligned*w>0)/(np.count_nonzero(w)+np.count_nonzero(adj))
            yield [seed,k,cond,method,z.shape[1],int(z.shape[1]==k),np.sum(score>=.9)/k,
                   f1,int(np.array_equal(np.sign(aligned),np.sign(w)) and z.shape[1]==k),
                   np.mean((pred-target)**2)**.5/norm,np.mean((naive-target)**2)**.5/norm]
if __name__=='__main__':
    groups=defaultdict(list)
    with open('runs.csv','w') as f:
        out=csv.writer(f);out.writerow('seed k condition method inferred count_correct recovered_fraction signed_F1 exact_graph nrmse additive_nrmse'.split())
        for seed in range(100,200):
            for row in run(seed):
                out.writerow(row);groups[tuple(row[2:4])].append(row[5:])
    for key,v in groups.items():print(key,np.round(np.mean(v,0),4))
