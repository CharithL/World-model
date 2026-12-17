"""E-U. All arrays indexed by case, then content or query, then action."""
import sys, itertools, hashlib, json, base64, zlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

E = np.eye(4)
I = np.arange(4)
maps = np.array(list(itertools.product(I, repeat=4)))
pairs = np.array([p for p in itertools.permutations(I) if p[2]<p[3]])
swap = [0,1,3,2]
def fit(x,y):
    return np.linalg.solve(x.T@x+1e-7*np.eye(x.shape[1]), x.T@y)
def row(a,i):
    return a[np.arange(len(a)),i]
def answers(w,m,b):
    return np.column_stack((w,row(b,m),b,row(b,w)))
def act(y,g):
    return ((y[:,6]==g)&(y[:,1]!=g)).astype(int)
def utility(y,g,d):
    return (np.where(d,y[:,6],y[:,1])==g)-.25*d
def acc(a,b):
    return float(np.mean(np.all((a==b).reshape(len(a),-1),axis=1)))
def dump(path,d):
    path.write_text(json.dumps(d,sort_keys=True,allow_nan=False,indent=1)+'\n')
def seedrun(seed):
    rng=lambda k:np.random.default_rng([34521,seed,k])
    r=rng(1)
    H=np.linalg.qr(r.normal(size=(4,4)))[0]
    side=int(r.integers(2))
    ids=r.permutation(256)
    pi=r.permutation(12)
    q=r.integers(4,size=256)
    def cases(kind):
        a,b=(ids[192:],pi[8:]) if kind=='new' else (ids[:192],pi[:8])
        ix,o,w,m=np.array(list(itertools.product(a,I,I,I))).T
        t=(w!=q[ix])&(m!=q[ix])
        if kind!='new':
            k=t if kind=='fit' else ~t
            ix,o,w,m=[v[k] for v in (ix,o,w,m)]
        n=len(ix)
        u=rng(dict(fit=2,new=3,old=4)[kind])
        p=pairs[u.choice(b,n)]
        p=np.where(u.integers(2,size=(n,1)),p,p[:,swap])
        e=pairs[u.choice(b,n)]
        e=np.where(u.integers(2,size=(n,1)),e,e[:,swap])
        g=u.integers(4,size=n)
        return ix,o,w,m,maps[ix],p,e,g
    def trace(p,e):
        # Three observed impulses from both ports. No response for slot 3.
        return np.concatenate([E[x[:,:3]] for x in ((p,e) if side==0 else (e,p))],1)
    def features(a,t):
        # For each old action and candidate output, a shared affine score.
        z=np.concatenate((np.ones((len(a),1,4)),t),1)
        return (E[a][:,:,None,:,None]*z.transpose(0,2,1)[:,None,:,None,:]).reshape(len(a),4,4,28)
    # Each reset fits four rows by unit delta updates on orthogonal inputs.
    readers=np.zeros((256,4,4))
    for j in I:
        readers+=H[j][None,:,None]*(E[maps[:,j]]-(H[j]@readers))[:,None,:]
    observed=(H@readers).argmax(2)
    assert np.array_equal(observed,maps)
    def panel(a,p):
        return np.take_along_axis(p,observed[a@[64,16,4,1]],1)
    ix,o,w,m,a,p,e,g=cases('fit')
    t=trace(p,e)
    y=answers(w,m,panel(a,p))
    visible=I!=q[ix,None]
    F=features(a,t)
    B=fit(F[visible].reshape(-1,28),E[y[:,2:6]][visible].reshape(-1,1))
    def predpanel(a,t):
        return (features(a,t)@B)[...,0].argmax(2)
    # Recover address scores only from observed current outcomes.
    def cross(x,f):
        return (x[:,None,:,None]*f[:,:,None,:]).reshape(len(x)*f.shape[1],-1)
    D=fit(cross(H[m],E[predpanel(a,t)].transpose(0,2,1)),E[y[:,1]].reshape(-1,1)).reshape(4,4)
    # Direct keep/write value regression. Both trial payoffs measured on reset copies.
    def valuefeatures(a,t,g,x):
        f=features(a,t)[np.arange(len(a)),:,g].reshape(len(a),-1)
        return (x[:,:,None]*f[:,None,:]).reshape(len(x),-1)
    V=[fit(valuefeatures(a,t,g,x),(y[:,j]==g).astype(float)) for x,j in [(H[m],1),(E[w],6)]]
    # Recurrent comparison: echo state per possible output with linear readout.
    u=rng(5)
    R=.65*np.linalg.qr(u.normal(size=(16,16)))[0]
    U=u.normal(0,.4,(7,16))
    def rec(a,t):
        h=np.zeros((len(a),4,16))
        for i in range(6):
            h=np.tanh(h@R+U[i]+t[:,i,:,None]*U[6])
        return (E[a][:,:,None,:,None]*np.concatenate((np.ones((len(a),4,1)),h),2)[:,None,:,None,:]).reshape(len(a),4,4,-1)
    C=fit(rec(a,t)[visible].reshape(-1,68),E[y[:,2:6]][visible].reshape(-1,1))
    def recurrent(a,t):
        return (rec(a,t)@C)[...,0].argmax(2)
    L=fit(cross(H[m],E[recurrent(a,t)].transpose(0,2,1)),E[y[:,1]].reshape(-1,1)).reshape(4,4)
    mode=np.array([np.bincount(v).argmax() for v in y.T])
    # Local table indexed by old action and observed trace of one port.
    def keys(t):
        return (t[:,:3].argmax(2)@[16,4,1])
    counts=np.zeros((64,4,4),int)
    np.add.at(counts,(np.broadcast_to(keys(t)[:,None],a.shape)[visible],a[visible],y[:,2:6][visible]),1)
    params=dict(readers=readers,H=H,side=side,ids=ids,pi=pi,q=q,B=B,D=D,V=V,R=R,U=U,C=C,L=L,mode=mode,counts=counts)
    raw=json.dumps({k:np.asarray(v).tolist() for k,v in params.items()},separators=(',',':')).encode()
    (out/f'{seed}.b85').write_bytes(base64.b85encode(zlib.compress(raw,9))+b'\n')
    def state(w,m,a,p,e):
        return np.column_stack((w,(H[m]@D).argmax(1),predpanel(a,trace(p,e))))
    def emit(s):
        return answers(s[:,0],s[:,1],s[:,2:])
    stats={}
    ix,o,w,m,a,p,e,g=cases('old')
    y=answers(w,m,panel(a,p))
    z=emit(state(w,m,a,p,e))
    stats.update(old=acc(z,y),held=acc(row(z[:,2:6],q[ix]),row(y[:,2:6],q[ix])))
    ix,o,w,m,a,p,e,g=cases('new')
    n=len(ix)
    t=trace(p,e)
    b=panel(a,p)
    y=answers(w,m,b)
    s=state(w,m,a,p,e)
    z=emit(s)
    correct=act(y,g)
    # Execute the chosen operation on the store before the actual reader acts.
    def live(d):
        store=H[np.where(d,w,m)]
        motor=(store[:,None,:]@readers[ix])[:,0,:].argmax(1)
        return row(p,motor)
    stale=(m!=w)&(m==o)
    never=(m!=w)&(m!=o)
    collision=(m!=w)&(y[:,1]==y[:,6])
    def reward(a,p,e,m,w):
        t=trace(p,e)
        keep,write=[valuefeatures(a,t,g,x)@v for x,v in zip((H[m],E[w]),V)]
        return (write-.25>keep).astype(int)
    def rr(p,e):
        return answers(w,(H[m]@L).argmax(1),recurrent(a,trace(p,e)))
    controls=dict(model=z,recurrent=rr(p,e),external=emit(state(w,m,a,e,p)),
                  copy=answers(w,m,np.broadcast_to(I,a.shape)),pre=answers(w,m,a),
                  flat=np.tile(mode,(n,1)),local=answers(w,m,counts[keys(t)[:,None],a].argmax(2)),
                  exact=answers(w,(H[m]@H.T).argmax(1),panel(a,np.column_stack((p[:,:3],6-p[:,:3].sum(1))))))
    def score(d):
        assert np.array_equal(live(d),np.where(d,y[:,6],y[:,1]))
        return dict(policy=acc(d,correct),value=float(utility(y,g,d).mean()),
                    rewrite=float(d[correct==1].mean()),keep=float(1-d[correct==0].mean()))
    for name,h in controls.items():
        stats[name]=dict(current=acc(h[:,1],y[:,1]),all=acc(h,y),**score(act(h,g)))
    assert stats['exact']['all']==1
    rd=reward(a,p,e,m,w)
    stats['reward']=score(rd)
    # For false cases, group by O,W and fixed maps, excluding M. Evaluate
    # all three false addresses per case before taking the conditional mode.
    hist=(E[b]*(I!=w[:,None])[:,:,None]).sum(1)
    stats.update(flag=float(np.where(m==w,1,hist.max(1)/3).mean()),
        world=acc(z[:,0],w),panel=acc(z[:,2:6],b),repair=acc(z[:,6],y[:,6]),
        change=acc(z[:,1]!=z[:,6],y[:,1]!=y[:,6]),collision=acc(z[collision,1],z[collision,6]),
        latent=min(acc(v,k) for v,k in zip(s.T,np.column_stack((w,m,b)).T)),
        disconnected=acc(emit(state(w,m,a,p,e[:,swap])),z))
    for key,k in [('stale',stale),('never',never)]:
        stats[key]=acc(z[k,:2],y[k,:2])
    # Cross live and disconnected switches. Same current action and opposite optimal choices.
    yp=answers(w,m,panel(a,p[:,swap]))
    flip=(yp[:,1]==y[:,1])&(act(yp,g)!=correct)
    for key,k in [('stale',stale),('never',never)]:
        mask=k&flip
        assert mask.any()
        stats[key+'_pairs']=int(mask.sum())
        ok={name:np.ones(n,bool) for name in ['model','reward','recurrent','external','pre']}
        for pp,yy in [(p,y),(p[:,swap],yp)]:
            for ee in [e,e[:,swap]]:
                for name,d in [('model',act(emit(state(w,m,a,pp,ee)),g)),('reward',reward(a,pp,ee,m,w)),
                               ('recurrent',act(rr(pp,ee),g)),('external',act(emit(state(w,m,a,ee,pp)),g)),
                               ('pre',act(controls['pre'],g))]:
                    ok[name]&=d==act(yy,g)
        stats[key+'_both']={name:float(v[mask].mean()) for name,v in ok.items()}
    def stable(h,truth):
        same=truth==y
        u=((h==z)|~same).all(1)
        before=((z==y)|~same).all(1)
        after=((h==y)|~same).all(1)
        return dict(stable=float(u.mean()),regress=int((before&~after).sum()),
                    correct=int((~before&after).sum()),other=int((~u&~before&~after).sum()))
    def edit(h,truth,k,j):
        return dict(full=acc(h,truth),changed=float(((h==truth)|(truth==y)).all(1).mean()),
                    primary=acc(h[k,j],truth[k,j]),**stable(h,truth))
    causal=[]
    u=rng(6)
    for j in range(6):
        ww,mm,aa=w.copy(),m.copy(),a.copy()
        v=[ww,mm,*aa.T][j]
        v[:]=(v+1)%4
        truth=answers(ww,mm,panel(aa,p))
        donor=state(ww,mm,aa,p,e)
        k=truth[:,j]!=y[:,j]
        assert k.any()
        def replace(r):
            h=s.copy()
            h[:,j]=r
            return emit(h)
        target=replace(donor[:,j])
        # Wrong-category edit on same slot at identical Euclidean distance.
        wrong=(s[:,j]+1+(donor[:,j]==(s[:,j]+1)%4))%4
        sham=replace(np.where(s[:,j]==donor[:,j],s[:,j],wrong))
        ab=replace(0)
        noise=u.normal(size=(n,4))
        noise-=noise.mean(1,keepdims=True)
        noise*=np.sqrt(.75)/np.linalg.norm(noise,axis=1,keepdims=True)
        random=replace((E[s[:,j]]+noise).argmax(1))
        causal.append(dict(input=edit(emit(donor),truth,k,j),state=edit(target,truth,k,j),
            advantage=acc(target[k,j],truth[k,j])-acc(sham[k,j],truth[k,j]),
            loss=acc(z[k,j],y[k,j])-acc(ab[k,j],y[k,j]),
            specific=acc(random[k,j],y[k,j])-acc(ab[k,j],y[k,j]),
            removal=stable(ab,truth),reward=acc(reward(aa,p,e,mm,ww),act(truth,g))))
    stats['causal']=causal
    def passes(d):
        return d['full']>=.90 and d['changed']>=.95 and d['primary']>=.95 and d['stable']>=.98
    f=stats
    gates=[
        f['world']>=.99 and min(f['stale'],f['never'])>=.95,
        f['model']['current']>=.95 and f['panel']>=.90,
        f['old']>=.90 and f['held']>=.95,
        f['repair']>=.95 and min(f['change'],f['collision'])>=.93,
        f['model']['all']>=.90,
        f['model']['current']-max(f['flag'],*(f[x]['current'] for x in ['copy','flat','external','pre','local']))>=.15,
        f['latent']>=.95,
        all(passes(d['input']) for d in causal) and f['disconnected']>=.99,
        all(passes(d['state']) for d in causal),
        min(d['advantage'] for d in causal)>=.40,
        min(d['loss'] for d in causal)>=.30 and min(d['specific'] for d in causal)>=.25,
        min(d['removal']['stable'] for d in causal)>=.95]
    for name in ['model','reward','recurrent']:
        f[name]['control_gate']=bool(min(f[name][k] for k in ['policy','rewrite','keep'])>=.95
            and min(f[k+'_both'][name] for k in ['stale','never'])>=.95
            and f['exact']['value']-f[name]['value']<=.01)
    gates.append(f['model']['control_gate'])
    f['checks']=[bool(x) for x in gates]
    f['joint']=all(gates)
    f['reward_sufficient']=f['reward']['control_gate'] and min(d['reward'] for d in causal)>=.99
    dump(out/f'{seed}.json',f)
    return f

if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir()
    with ProcessPoolExecutor(int(sys.argv[2])) as pool:
        fs=list(pool.map(seedrun,range(3452101,3452117)))
    summary=dict(checks=np.sum([f['checks'] for f in fs],0).tolist(),
        joint=sum(f['joint'] for f in fs),reward=sum(f['reward_sufficient'] for f in fs),
        recurrent=sum(f['recurrent']['control_gate'] and f['recurrent']['all']>=.90 for f in fs))
    print(summary)
    dump(out/'summary.json',summary)
    files=sorted(out.iterdir())
    (out/'manifest.sha256').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+x.name+'\n' for x in files))
