from study import *
# Reuse identical random draws as streams, retaining both raw frames.
def sample(r,n,cal=False):
    a=r.integers(-2,3,n)
    p=r.random(n)<.32 if cal else np.zeros(n,bool)
    o=r.integers(-2,3,n);o[p]=0
    loc=r.integers(L,size=n)
    last=(loc+o-a)%L
    def view(z):
        d=(np.arange(L)-z[:,None]+15)%L-15
        return np.exp(-d**2/1.6)+r.normal(0,.17,(n,L))
    return a,p,o,view(loc),view(last),last
def trial(seed):
    r=np.random.default_rng(seed+14000)
    batches=sample(r,N,True),sample(r,N),sample(r,M)
    idx=[perm(r,n) for n in (N,N,M)]
    rng=np.random.default_rng(seed+34542)
    h=128
    W=rng.normal(0,.4,(L,h));R=rng.normal(0,.9/h**.5,(h,h))
    U=rng.normal(0,.35,(5,h));bias=rng.normal(0,.3,h)
    def active(z):return np.tanh(z-z.mean(1,keepdims=True))
    def features(b,i,m,learn):
        a,p=channels(b,i,m)
        first=active(b[3]@W+bias)
        return active(b[4]@W+first@learn+bias+(U[a+2] if m in 'BCE' else 0))
    def future(b):
        t=(b[5]+8*b[2])%L
        d=(np.arange(L)-t[:,None]+15)%L-15
        return np.exp(-d**2/1.6)+rng.normal(0,.17,d.shape),t
    y,_=future(batches[1]);_,t=future(batches[2])
    for m in 'ABCDE':
        use=channels(batches[0],idx[0],m)[1]
        if not use.any():use=np.ones(N,bool)
        first=active(batches[0][3][use]@W+bias)
        # local lagged delta rule predicts second sensory population from first and motor
        target=active(batches[0][4][use]@W+bias)
        u=U[channels(batches[0],idx[0],m)[0][use]+2] if m in 'BCE' else 0
        rr=R.copy()
        for step in range(20):
            rr+=.08*first.T@(target-first@rr-u)/len(first)
        for learned in (False,True):
            train,test=[features(b,i,m,rr if learned else R) for b,i in zip(batches[1:],idx[1:])]
            obj,self_=r2(train,np.c_[batches[1][2],batches[1][0]],test,np.c_[batches[2][2],batches[2][0]])
            w=np.zeros((h,L))
            cov=train.T@train/N;xy=train.T@y/N
            for step in range(80):w+=.04*(xy-cov@w)
            pred=(test@w).argmax(1)
            yield [seed,m,learned,obj,self_,(pred==t).mean(),err(pred,t).mean()]
def worker(i):return list(trial(i))
if __name__=='__main__':
    with Pool(5) as pool,open('recurrent.csv','w') as f:
        w=csv.writer(f);w.writerow('seed mode plastic object_r2 self_r2 accuracy error'.split())
        for rows in pool.imap(worker,range(100)):w.writerows(rows)
