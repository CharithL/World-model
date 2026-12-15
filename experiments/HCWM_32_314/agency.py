from utility import *
def partner(rng,t):
    q=np.arange(len(t))
    for sl in [T,V,E]:
        r=np.arange(len(t))[sl]
        for task in np.unique(t[sl]):
            a=rng.permutation(r[t[sl]==task])
            q[a]=np.roll(a,1)
    assert (q!=np.arange(len(q))).all() and (t==t[q]).all()
    return q
def sample(seed,X,B,t):
    rng=np.random.default_rng(seed+1100000)
    N=len(X);p=partner(rng,t)
    w=coin(rng,N).astype(int);selected=coin(rng,N).astype(int)
    cmd=pm(coin(rng,N));g=coin(rng,N);en=coin(rng,N)
    fee=rng.choice(np.array([.05,.2,.4],'f'),N);fee[E]=.2
    b=np.stack([B,B[p]],1)
    def ctx(route,enabled):
        return np.column_stack([2*cmd,-2*cmd,2*cmd*(1-2*route),pm(g)*2,pm(enabled)*2,(fee-.2)*5]).astype('f')
    y=cost(b[np.arange(N),w,selected],g,en,np.zeros(N,'f'),fee)
    return p,w,selected,b,ctx,y,en,g,fee
def trainroute(seed,X,p,w,sel,context,y,typ):
    rng=np.random.default_rng(seed+1120000)
    enc=Net(rng,[67,24])
    out=Net(rng,[54,64,32,1])
    rows=np.arange(32768)
    xx=np.stack([X[rows,sel[T]],X[p[T],sel[T]]],1)
    epochs=22
    for t in range(epochs):
        lr=.004*(1-.9*t/epochs)
        for i in rng.permutation(rows).reshape(-1,256):
            h=enc.f(xx[i].reshape(-1,67),True).reshape(-1,48)
            v=out.f(np.concatenate([h,context[i]],1))
            e=out.b((v-y[i,None])/len(i),lr)
            enc.b(e[:,:48].reshape(-1,24),lr,True)
    save(seed,'route_'+typ,enc,out)
    return enc,out
def runroute(seed):
    X,B,Y,t=read(seed);s=Stats(t[E])
    p,w,sel,b,ctx,y,en,g,fee=sample(seed,X,B,t)
    b=b[E];n=len(b);a,c,j=b.transpose(3,0,1,2)[:3]
    discard=(c.sum(2)==2)&(j[:,:,0]==j[:,:,1])&(a[:,:,0]!=a[:,:,1])
    err=(np.where(en[E,None,None],j,a)!=g[E,None,None])+en[E,None,None]*c*fee[E,None,None]
    alt=(a!=g[E,None,None]).astype('f')
    delta=err[:,:,0]-err[:,:,1]
    conflict=(delta[:,0]*delta[:,1]<0)
    s.count('conflict_n',conflict)
    s.count('discard_routes_n',discard.sum(1)>0)
    for typ in ['full','pref']:
        x=X if typ=='full' else pref(X)
        enc,m=trainroute(seed,x,p,w,sel,ctx(w,en),y,typ)
        h=enc.f(x[E].reshape(-1,67),True).reshape(n,2,24)
        H=np.stack([h,h[p[E]-40960]],2)
        def calc(H,route,avail=en):
            z=ctx(route,avail)[E]
            return m.f(np.c_[H.reshape(-1,48),np.repeat(z,2,axis=0)]).reshape(-1,2)
        good=[];active=[];idle=[];dgood=[];savings=[];negative=[]
        for k in [0,1]:
            pred=calc(H,k);good.append(rank(pred,err[:,k]))
            savings.append(err[:,k].mean(1)-err[np.arange(n),k,pred.argmin(1)])
            negative.append(rank(calc(H,.5),err[:,k]))
            dgood.append(rank(calc(H,k,np.zeros_like(en)),alt[:,k]))
            for ls,who in [(active,k),(idle,1-k)]:
                patch=H.copy();patch[:,:,who]=H[:,::-1,who]
                ls.append(rank(calc(patch,k),err[:,k]))
        mean=lambda z:np.mean(z,axis=0)
        s.add(typ+'_saving',mean(savings))
        s.add(typ+'_attrib',mean(good),conflict)
        s.add(typ+'_both',good[0]*good[1],conflict)
        s.add(typ+'_nofeedback',mean(negative),conflict)
        s.add(typ+'_active_drop',mean(good)-mean(active),conflict)
        s.add(typ+'_idle_drop',mean(good)-mean(idle),conflict)
        s.add(typ+'_dissociation',mean(idle)-mean(active),conflict)
        for task in [1,2]:
            mask=(t[E]==task)[:,None]&discard
            s.r[task][typ+'_blocked']=float(np.stack(dgood,1)[mask].mean())
            s.r[task]['blocked_n']=int(mask.sum())
        # Also split conflicts by whether correction was possible
        for val in [0,1]:
            s.add(typ+'_avail'+str(val),mean(good),conflict&(en[E]==val))
    for task,r in s.r.items():
        r['attrib_adv']=r['full_attrib']-r['pref_attrib']
        r['blocked_adv']=r['full_blocked']-r['pref_blocked']
    dump(f'results/agency_{seed}.json',s.r)
if __name__=='__main__':runroute(int(sys.argv[1]))
