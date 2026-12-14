"""Run with Python 3.10+ and numpy. All matrices are [effect, cause].
The simulator and exact evaluator know the graph. fit() sees only X and U.
"""
import numpy as np, csv, itertools
from collections import defaultdict
N=8
def graph(r):
    w=np.zeros((N,N))
    for i in range(1,N):
        k=1 if i==1 or r.random()<.35 else 2
        w[i,r.choice(i,k,replace=False)]=r.choice([-1.,1.],k)*.8/k
    p=r.permutation(N)
    return w[np.ix_(p,p)],p
def samples(w,p,r,steps,stress):
    n=len(w); u=np.zeros((steps,n))
    u[np.arange(steps),r.integers(n,size=steps)]=r.choice([-1.,1.],steps)
    if stress=='passive': u[:]=0
    if stress=='partial': u[:,n//2:]=0
    x=np.zeros_like(u)
    for j in np.argsort(p):
        mu=(w[j]*x).sum(1)
        if stress=='xor' and np.count_nonzero(w[j])==2:
            mu=.8*np.prod(x[:,w[j]!=0],axis=1)
        y=np.where(r.random(steps)<(1+mu)/2,1.,-1.)
        x[:,j]=np.where(u[:,j]!=0,u[:,j],y)
    if stress=='flip10':
        x*=np.where((u==0)&(r.random(x.shape)<.1),-1,1)
    return x,u

def fit(x,u,kind):
    # Each row is a fresh trial. Rows with u=0 everywhere have no motor trace.
    if kind=='association':
        w=x.T@x/len(x)
    else:
        if kind=='shuffle': u=np.roll(u,1,axis=0)
        counts=np.maximum((u*u).sum(0),1)
        t=x.T@u/counts
        if kind=='raw': w=t.copy()
        else:
            w=np.zeros_like(t)
            for _ in range(12):
                # Equivalent to averaging (x_i - sum_k w_ik x_k) u_j over probes of j.
                w+=.6*(t-w@t)
                np.fill_diagonal(w,0)
                np.clip(w,-1,1,out=w)
    np.fill_diagonal(w,0)
    w[abs(w)<.2]=0
    return w

def tests(n):
    rows=[]
    for i,j in itertools.combinations(range(n),2):
        for a,b in itertools.product([-1,1],repeat=2):
            z=np.zeros(n); z[i]=a; z[j]=b; rows.append(z)
    return np.array(rows)
def rollout(w,d):
    # Bounded synchronous mean propagation for n rounds, including cyclic estimates.
    h=d.copy()
    for _ in w: h=np.where(d!=0,d,np.clip(h@w.T,-1,1))
    return h
def exact(w,p,d,xor):
    if not xor: return rollout(w,d)
    # Enumerate complete binary outcomes to preserve dependencies in nonlinear worlds.
    states=np.array(list(itertools.product([-1.,1.],repeat=len(w))))
    mass=np.ones((len(d),len(states)))
    for j in np.argsort(p):
        mu=states@w[j]
        if np.count_nonzero(w[j])==2: mu=.8*np.prod(states[:,w[j]!=0],axis=1)
        mass*=np.where(d[:,j,None]!=0,d[:,j,None]==states[:,j],(1+mu*states[:,j])/2)
    assert np.allclose(mass.sum(1),1)
    return mass@states

def score(w,v,d,target):
    tp=np.count_nonzero(w*v>0)
    f=2*tp/(np.count_nonzero(w)+np.count_nonzero(v))
    err=abs(rollout(v,d)-target)[d==0]/2
    return [f,err.mean(),int(np.array_equal(np.sign(w),np.sign(v)))]
def main():
    d=tests(N); data=[]
    for seed in range(100):
        w,p=graph(np.random.default_rng(seed))
        for mode in ['linear','passive','partial','flip10','xor']:
            target=exact(w,p,d,mode=='xor')
            x,u=samples(w,p,np.random.default_rng(10000+seed),4096,mode)
            for m in ([256,1024,4096] if mode=='linear' else [4096]):
                for kind in ['association','raw','shuffle','residual','constant']:
                    v=fit(x[:m],u[:m],kind) if kind!='constant' else np.zeros_like(w)
                    data.append([mode,m,kind,seed,*score(w,v,d,target)])
    with open('runs.csv','w') as f:
        out=csv.writer(f);out.writerow(['world','episodes','method','seed','signed_F1','MAE','exact_graph']);out.writerows(data)
    groups=defaultdict(list)
    for *key,s,a,b,c in data: groups[tuple(key)].append([a,b,c])
    r=np.random.default_rng(87);idx=r.integers(100,size=(3000,100))
    with open('summary.csv','w') as f:
        out=csv.writer(f);out.writerow(['world','episodes','method']+[k+t for k in ['F1','MAE','exact'] for t in ['','_low','_high']])
        for k,vals in groups.items():
            z=np.array(vals); bands=np.percentile(z[idx].mean(1),[2.5,97.5],axis=0)
            out.writerow([*k,*np.vstack((z.mean(0),bands)).T.flatten()])
            if k[2]=='residual' or k[:2]==('linear',4096): print(k,z.mean(0),bands[:,0])
    a=np.array(groups['linear',4096,'raw'])-np.array(groups['linear',4096,'residual'])
    print('paired MAE reduction',a[:,1].mean(),np.percentile(a[idx,1].mean(1),[2.5,97.5]))
if __name__=='__main__': main()
