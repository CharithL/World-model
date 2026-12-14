import numpy as np, csv, time
from multiprocessing import Pool
L=31;N=4096;M=2048
def streams(r,n,cal=False):
    # 31-receptor periodic retina. Adjacent views, not labelled velocities.
    motor=r.integers(-2,3,n)
    pair=r.random(n)<.32 if cal else np.zeros(n,bool)
    obj=r.integers(-2,3,n);obj[pair]=0
    loc=r.integers(L,size=n)
    last=(loc+obj-motor)%L
    def view(p):
        dx=(np.arange(L)-p[:,None]+L//2)%L-L//2
        return np.exp(-dx**2/1.6)+r.normal(0,.17,(n,L))
    x,y=view(loc),view(last)
    # Inherited retinotopic detector bank (not learned object slots).
    d=np.arange(-4,5)
    sim=np.column_stack([(np.roll(x,k,1)*y).sum(1) for k in d])
    v=d[sim.argmax(1)]
    return motor,pair,obj,v,y,last
def perm(r,n):
    return (np.arange(n).reshape(-1,32)//32*32+np.argsort(r.random((n//32,32)),axis=1)).ravel()
def channels(batch,idx,mode):
    a,p,o,v,y,last=batch
    if mode=='C':return a[idx],p[idx]
    return (a if mode in ['B','E'] else a*0,p if mode in ['B','D'] else p&False)
def fit(train,idx,mode):
    a,p=channels(train,idx,mode)
    v=train[3]
    # normalized coactivity: motor unit -> expected retinal change
    use=p if p.any() else np.ones(len(v),bool)
    return np.bincount(a[use]+2,v[use],minlength=5)/np.maximum(1,np.bincount(a[use]+2,minlength=5))
def r2(z,w,x,y):
    b=np.linalg.lstsq(np.c_[z,np.ones(len(z))],w,rcond=None)[0]
    return 1-((np.c_[x,np.ones(len(x))]@b-y)**2).mean(0)/y.var(0)
def bank(z,v):
    # source and return coactivation per direction bin. Return map inferred by
    # winner units from sensed positions; never pass true speeds to learner.
    k=np.zeros((17,L))
    np.add.at(k,(z+8,v%L),1)
    k+=1.e-5
    return k/k.sum(1,keepdims=True)
def err(p,t):
    dist=abs(p-t)%L
    return np.minimum(dist,L-dist)
def motion(seed):
    r=np.random.default_rng(14000+seed)
    train,dev,test=streams(r,N,True),streams(r,N),streams(r,M)
    i,j,k=[perm(r,m) for m in (N,N,M)]
    tar=np.c_[test[2],test[0]]
    probe=np.c_[dev[2],dev[0]]
    shuffled=r.permutation(M)
    # Return frames for learning under three physics regimes, common across agents.
    labels={}
    for g in [1,4,8]:
        for env,v in [('stop',dev[2]),('continue',dev[2]-dev[0]),('reverse',-dev[2])]:
            pos=(dev[5]+v*g)%L
            dx=(np.arange(L)-pos[:,None]+L//2)%L-L//2
            restored=np.exp(-dx**2/1.6)+r.normal(0,.17,(N,L))
            labels[env,g]=(restored.argmax(1)-dev[4].argmax(1))%L
    for mode in 'ABCDEL':
        m='B' if mode=='L' else mode
        weights=fit(train,i,m)
        def features(data,idx,lesion=False):
            a,p=channels(data,idx,m)
            return data[3]-(0 if lesion else weights[a+2])
        z=features(dev,j);x=features(test,k,mode=='L')
        obj,self_=r2(z,probe,x,tar)
        code=np.rint(z).astype(int);state=np.rint(x).astype(int)
        last=test[4].argmax(1)
        for g in [1,4,8]:
            def forecast(kind):
                lag=bank(code,labels[kind,g])[state+8].argmax(1)
                return (last+lag)%L
            f=forecast('stop');c=forecast('continue');rev=forecast('reverse')
            truth=(test[5]+test[2]*g)%L;back=(test[5]-test[2]*g)%L
            same=(test[5]+(test[2]-test[0])*g)%L
            yield [seed,mode,g,obj,self_,obj-self_,np.mean(f==truth),np.mean(f[shuffled]==truth),err(f,truth).mean(),err(f,back).mean(),err(rev,back).mean(),err(c,same).mean(),err(c,truth).mean(),np.mean(last==truth)]
def operator(seed):
    r=np.random.default_rng(62000+seed)
    def image(n):
        return r.choice([-1.,1.],(n,8,8)).astype('f')
    def act(x,k):
        if k==0:return np.roll(x,2,2)
        if k==1:return np.rot90(x,1,(1,2))
        ids=np.rint((np.arange(8)-3.5)/1.45+3.5).astype(int)
        return x[:,ids][:,:,ids]
    a=r.integers(3,size=N);p=r.random(N)<.45;idx=perm(r,N)
    x=image(N);y=image(N)
    for h in range(3):
        use=p&(a==h);y[use]=act(x[use],h)
    x=x.reshape(N,64);y=y.reshape(N,64)
    # Held-out continuous textures; only individual actions seen in training.
    q=r.normal(size=(M,8,8)).astype('f')
    target=act(act(act(q,0),1),2).reshape(M,64)
    q=q.reshape(M,64)
    for mode in 'ABCDE':
        a1=a[idx] if mode=='C' else a if mode in 'BE' else a*0
        p1=p[idx] if mode=='C' else p if mode in 'BD' else np.ones(N,bool)
        mats=[]
        for h in range(3):
            take=p1&(a1==(h if mode in 'BCE' else 0))
            xx=x[take];yy=y[take]
            w=np.zeros((64,64),'f')
            for _ in range(12):w+=.55*(xx.T@(yy-xx@w))/len(xx)
            mats.append(w)
        pred=q@mats[0]@mats[1]@mats[2]
        cost=lambda z:np.mean((z-target)**2,1)
        yield [seed,mode,np.sqrt(cost(pred).mean()/np.mean(target**2)),np.mean(cost(pred)<np.min([cost(q@w) for w in mats],0))]
def run(s):return list(motion(s)),list(operator(s))
if __name__=='__main__':
    t=time.time()
    with Pool(5) as pool,open('motion.csv','w') as f,open('composition.csv','w') as g:
        a=csv.writer(f);b=csv.writer(g)
        a.writerow('seed mode gap object_r2 self_r2 T4 accuracy permuted stop_error reverse_error retrained_reverse continue_error continue_to_stop last'.split())
        b.writerow('seed mode nrmse closer'.split())
        for x,y in pool.imap(run,range(100)):a.writerows(x);b.writerows(y)
    print(time.time()-t)
