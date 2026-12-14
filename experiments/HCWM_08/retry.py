from recover import *
import itertools as it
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
    
    s=draw(a@motor);test=draw(np.zeros((1024,k)))
    nuisance=r.normal(size=(n+len(test),3))@mix[k:]
    noise=r.normal(size=nuisance.shape)
    both=np.vstack([s,test])
    for cond in ['normal','missing']:
        def signal(y):
            h=(y*np.roll(y,1,1))@poly
            return h if cond=='parity' else y@mix[:k]+(.65*h if cond=='nonlinear' else 0)
        theta=motor.copy()
        if cond=='missing':
            theta[:,0]=0
            both[:n]=draw(a@theta)
        raw=signal(both)+nuisance+noise*(.35 if cond=='noise' else .1)
        x=raw[:n]; xt=raw[n:]
        z,enc,alias=learn(x,a,'delta')
        m=binary(x,z)
        acc=0
        if m is not None:
            y=apply(xt,np.sign(xt@enc),m)
            acc=(1+abs(y@test[:,0])/len(y))/2
        mae=base=exact=nonroot=np.nan
        if cond=='missing':
            queries=d[np.count_nonzero(d@theta,axis=1)==2]
            truth=meanlaw(queries@theta)@states[:,0]
            base=abs(truth).mean()/2
            mae=base;exact=0;nonroot=int(np.any(w[0]))
            if m is not None:
                orient=np.sign(y@test[:,0])
                u=a@alias
                moment=u/np.maximum(1,(u*u).sum(0))
                total=z.T@moment
                response=apply(x,z,m)@moment
                # Estimate direct parents of the uncontrollable node only.
                parent=response@np.linalg.pinv(total,rcond=.01)
                parent[abs(parent)<.28]=0
                transform=alias.T@theta/np.maximum(1,abs(alias).sum(0))[:,None]
                exact=int(np.array_equal(np.sign(orient*parent@transform),np.sign(w[0])))
                from previous import model,rollout
                adj,_=model(z,u,x)
                guess=np.clip(rollout(adj,queries@alias)@parent,-1,1)
                mae=abs(orient*guess-truth).mean()/2
        yield [seed,cond,k,z.shape[1],int(m is not None),acc,nonroot,exact,mae,base]
if __name__=='__main__':
    with open('binary.csv','w') as f:
        o=csv.writer(f);o.writerow(['seed','condition','true_count','motor_count','extra','agreement','has_parents','parents_exact','pair_mae','zero_mae'])
        for i in range(100,300):o.writerows(run(i))
