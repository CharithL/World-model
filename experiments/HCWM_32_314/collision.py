from utility import *
def data(seed,folder='fresh'):
    x,b,_,t=read(seed,folder);x2,b2,_,t2=read(str(seed)+'b',folder)
    assert (t==t2).all() and np.array_equal(x[:,0,32:64],x2[:,0,32:64])
    return np.c_[x[:,0],x2[:,0,:32],x2[:,0,64:]],np.stack([b[:,0,:2],b2[:,0,:2]],1),t
def query(goal,price,out):
    return np.stack(np.broadcast_arrays(2*pm(np.asarray(goal)),4*(np.asarray(price)-.5),3*(np.asarray(out)-.5)),axis=-1).astype('f')
def schedule(seed,n):
    rng=np.random.default_rng(seed+120000)
    u=pm(coin(rng,n));k=coin(rng,n).astype(int)
    g=coin(rng,n);p=.25+.5*coin(rng,n);o=.125+.25*rng.integers(0,4,n).astype('f')
    a=coin(rng,n)
    def control(route):return np.stack([2*u,-2*u,2*u*(1-2*route)],1).astype('f')
    return control,k,g,p,o,a
def train(seed,model,x,q,y):
    rng=np.random.default_rng(seed+12000000)
    early=model=='direct'
    enc=Net(rng,[108,64,32] if early else [105,64,32])
    head=Net(rng,[32 if early else 35,48,1])
    epochs=28
    for it in range(epochs):
        lr=.003*(1-.90*it/epochs)
        for i in rng.permutation(len(y)).reshape(-1,256):
            z=enc.f(np.concatenate([x[i],q[i]],1) if early else x[i],True)
            v=head.f(z if early else np.concatenate([z,q[i]],1))
            d=head.b((v-y[i,None])/len(i),lr)
            enc.b(d[:,:32],lr,True)
    save(seed,'collision_'+model,enc,head)
    return enc,head
def run(seed):
    X,b,t=data(seed);n=len(X);S=Stats(t[E])
    ctrl,k,g,p,o,a=schedule(seed,n)
    # Center at known outside payoff. Conditional on data, E[target] = utility - outside.
    A,C=b[np.arange(n),k].T
    ret=np.where(a==1,(A==g)-p*C,o)
    y=2*pm(a)*(ret-o)
    Z=np.c_[X,ctrl(k)]
    Q=query(g,p,o)
    B=b[E];A0,C0=B.transpose(2,0,1)
    collision=(A0==C0).all(1)&(A0[:,0]!=A0[:,1])
    S.count('collision_n',collision)
    for model in ['delayed','pref','direct']:
        z=Z.copy()
        if model=='pref':z[:,:32]=0;z[:,67:99]=0
        enc,m=train(seed,model,z[T],Q[T],y[T])
        z0=z[E].copy();z1=z0.copy()
        z0[:,-3:]=ctrl(0)[E];z1[:,-3:]=ctrl(1)[E]
        late=model!='direct'
        def out(h,g,p,o):
            q=np.broadcast_to(query(g,p,o),(len(h),3))
            return m.f(np.concatenate([h,q],1) if late else enc.f(np.concatenate([h,q],1),True))[:,0]
        h=enc.f(np.concatenate([z0,z1]),True) if late else np.concatenate([z0,z1])
        def both(g,p,o):return out(h,g,p,o).reshape(2,-1).T
        def accuracy(v,y):return (.5+.5*np.sign(v)*np.sign(y))
        key=model+'_'
        s=both(0,1,0);initial=both(1,1,0)
        target=(1-A0)-C0
        good=accuracy(s,target)
        S.add(key+'reversed',good.mean(1),collision)
        S.add(key+'both',good.prod(1),collision)
        S.add(key+'spread',abs(initial[:,0]-initial[:,1]),collision)
        S.add(key+'initial_abs',abs(initial).mean(1),collision)
        S.add(key+'reversed_abs',abs(s-target).mean(1),collision)
        for goal in [0,1]:
            v=both(goal,.5,.75);u=(A0==goal)-.5*C0-.75
            conflict=u[:,0]*u[:,1]<0
            S.count(f'conflict{goal}_n',conflict)
            S.add(key+f'ordinary{goal}',accuracy(v,u).mean(1),conflict)
        if model!='delayed':continue
        v=enc.f(z[V],True)
        D,intercept=lin(v,pm(b[np.arange(n)[V],k[V]]))
        save(seed,'directions',enc,D=D,intercept=intercept)
        R=h.reshape(2,-1,32)[:,collision];hh=R.reshape(-1,32)
        diff=(R[::-1]-R).reshape(-1,32)
        wanted=B[collision].transpose(1,0,2)
        sign=(wanted[::-1]-wanted).reshape(-1,2)
        def contrast(h):
            # A = value at goal 1 plus constant when check price is low (also depends on C)
            # Symmetric difference cancels the fee. C = minus mean at high price, scaled.
            v1=out(h,1,.75,.375);v0=out(h,0,.75,.375)
            return np.c_[out(h,1,.25,.375),-(v1+v0)/1.5]
        base=contrast(hh)
        rng=np.random.default_rng(seed+80000)
        tasks=t[E][collision]
        for j,name in enumerate(['A','C']):
            q=D[:,1-j];d=D[:,j]-q*(q@D[:,j])/(q@q)
            d=d/np.linalg.norm(d)
            edit=(diff@d)[:,None]*d[None,:]
            noise=rng.normal(size=edit.shape).astype('f')
            noise*=np.linalg.norm(edit,axis=1,keepdims=True)/np.linalg.norm(noise,axis=1,keepdims=True)
            for tag,e in [('edit',edit),('random',noise)]:
                change=contrast(hh+e)-base
                for task in [1,2]:
                    for label,val in [('effect',sign[:,j]*change[:,j]),('leak',abs(change[:,1-j]))]:
                        S.r[task][name+'_'+tag+'_'+label]=float(val.reshape(2,-1)[:,tasks==task].mean())
    for task,r in S.r.items():
        for model in ['delayed','pref','direct']:
            r[model+'_ordinary']=.5*(r[model+'_ordinary0']+r[model+'_ordinary1'])
        for model in ['pref','direct']:r['adv_'+model]=r['delayed_reversed']-r[model+'_reversed']
        for e in ['A','C']:r[e+'_net']=r[e+'_edit_effect']-r[e+'_random_effect']
    dump(f'results/collision_{seed}.json',S.r)
if __name__=='__main__':run(int(sys.argv[1]))
