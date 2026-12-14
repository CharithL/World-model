"""Track-free readout. No identity or cross-frame assignments during training."""
from sim import *
def scene(seed):
    r=np.random.default_rng(18000+seed)
    moments=[]
    tests=[]
    for episode in range(60):
        n=r.integers(4,10)
        p=r.random((n,2))*L
        v=unit(r.random(n)*6.28)*r.uniform(.45,1.15,(n,1))
        color=r.dirichlet([1]*3,n)*1.8;odor=r.dirichlet([1]*3,n)
        if episode<36:
            prev=None
            for t in range(10):
                p=(p+v-r.normal(0,.3,2))%L
                frame=render(r,p,color,odor)
                # Only compare same lattice site; no proximity matching or target IDs.
                mask=frame[:,:,:3].sum(2)>.68
                if prev is not None:
                    a=mask&last
                    moments.append(np.stack([prev[a],frame[a]],1))
                prev=frame;last=mask
        else:
            # Offline evaluation at true centers. Never given to feature learner.
            f=[]
            for t in [0,13]:
                pos=(p+t*v)%L
                pix=np.rint(pos).astype(int)%L
                f.append(render(r,pos,color,odor)[pix[:,0],pix[:,1]])
            tests.append(f)
    a,b=np.concatenate(moments).transpose(1,0,2)
    mu=(a+b).mean(0)/2
    a-=mu;b-=mu
    c=(a.T@a+b.T@b)/(2*len(a))
    d,v=np.linalg.eigh(c)
    q=v/np.sqrt(d+.00001)
    def slow(y):
        lag=a.T@y/len(a)
        return q@np.linalg.eigh(q.T@(lag+lag.T)@q)[1][:,-2:]
    for name,w in [('lag',slow(b)),('shuffled',slow(r.permutation(b))),('PCA',v[:,-2:]),('raw',np.eye(6))]:
        total=good=0
        for x,y in tests:
            idx=np.argmin(np.linalg.norm((x[:,None]-y)@w,axis=2),axis=1)
            good+=np.sum(idx==np.arange(len(idx)));total+=len(idx)
        yield [seed,name,good,total,good/total,len(tests)/total]
def list_scene(s):return list(scene(s))
if __name__=='__main__':
    with Pool(6) as pool,open('features.csv','w') as f:
        o=csv.writer(f);o.writerow('seed method correct total accuracy chance'.split())
        for rows in pool.imap(list_scene,range(60)):o.writerows(rows)
