"""HCWM E-W. Synthetic inputs only. All tasks scored on the same split."""
import numpy as np
import itertools, sys, json, base64, zlib, hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

I=np.arange(4)
E=np.eye(4)
maps=np.array(list(itertools.product(I,repeat=4)))
pairs=np.array([v for v in itertools.permutations(I) if v[2]<v[3]])
swap=[0,1,3,2]
def dump(path,d):
    path.write_text(json.dumps(d,sort_keys=True,indent=1,allow_nan=False,default=lambda x:x.item())+'\n')
def row(x,i):
    return x[np.arange(len(i)),i]
def ans(w,m,b):
    return np.column_stack([w,row(b,m),b,row(b,w)])
def value(y):
    return E[y[:,6]]-E[y[:,1]]
def match(a,b):
    assert len(a)>0
    return float((a==b).reshape(len(a),-1).all(1).mean())
def ridge(x,y):
    return np.linalg.solve(x.T@x+1e-7*np.eye(x.shape[1]),x.T@y)
def contrast(y):
    return E[y][:,:,1:].reshape(len(y),-1)
def fallback(b):
    damage=((b[:,:,None]!=b[:,None,:]) & (b==b[:,[1,2,3,0]])[:,:,None]).sum(1)
    return damage.argmin(1),damage
def stable(y,yp,z,zp):
    protected=y==yp
    ok=((z==zp)|~protected).all(1)
    before=((z==y)|~protected).all(1)
    after=((zp==y)|~protected).all(1)
    return dict(stable=ok.mean(),regress=(before&~after).sum(),correct=(~before&after).sum(),other=(~ok&~before&~after).sum())
def random_like(v,r):
    u=r.normal(size=v.shape)
    return u*(np.linalg.norm(v,axis=1)/np.linalg.norm(u,axis=1))[:,None]

def state(F,X,P):
    A,B,Q,L,V=P
    # Sum four command-conditioned transitions from the pulse trace,
    # then integrate the private and current-world observations.
    h=(F.reshape(-1,112)@A).reshape(-1,4,12)+(X@B)[:,None,:]
    skip=((F.reshape(-1,112)@V).reshape(-1,4,8)*X[:,None,:]).sum(2)
    return h.reshape(-1,48),skip

def heads(h,skip,P,cache=False):
    A,B,Q,L,V=P
    n=len(h)
    h=h.reshape(n,4,12)
    t=np.column_stack([h.reshape(-1,12),np.ones(n*4)])
    outer=(t[:,:,None]*t[:,None,:]).reshape(-1,169)
    y=(outer@Q).reshape(n,4,7)
    y[:,:,6]+=skip
    world=np.column_stack([h.mean(1),np.ones(n)])@L
    if cache:return t,outer,y,world
    return np.column_stack([world.argmax(1),y[:,:,:6].argmax(1)]),y[:,:,6]

def lossgrad(P,F,X,T,W,mask):
    h,skip=state(F,X,P)
    t,outer,y,world=heads(h,skip,P,True)
    dy=(y-T)*mask
    dw=(world-W)*mask[0,0,0]
    loss=(np.square(dy).sum()+np.square(dw).sum())/(2*len(X))
    dy/=len(X)
    dw/=len(X)
    A,B,Q,L,V=P
    dQ=outer.T@dy.reshape(-1,7)
    dL=np.column_stack([h.reshape(-1,4,12).mean(1),np.ones(len(X))]).T@dw
    g=(dy.reshape(-1,7)@Q.T).reshape(-1,13,13)
    dh=((g+g.transpose(0,2,1))@t[:,:,None])[:,:12,0].reshape(-1,4,12)
    dh+=(dw@L[:-1].T)[:,None,:]/4
    fl=F.reshape(-1,112)
    return loss,[fl.T@dh.reshape(-1,12),X.T@dh.sum(1),dQ,dL,
                 fl.T@(dy[:,:,6,None]*X[:,None,:]).reshape(-1,8)]

def train(F,X,y,q,seed,joint):
    T=np.concatenate([E[y[:,1:]].transpose(0,2,1),value(y)[:,:,None]],2)
    W=E[y[:,0]]
    mask=np.ones_like(T)
    mask[np.arange(len(y)),:,1+q]=0
    if not joint:mask[:,:,:6]=0
    r=np.random.default_rng([34523,seed,5])
    P=[r.normal(0,sd,size=shape) for sd,shape in zip([.07,.2,.07,.1,.01],[(112,12),(8,12),(169,7),(13,4),(112,8)])]
    m=[np.zeros_like(a) for a in P]
    v=[np.zeros_like(a) for a in P]
    trace=[]
    for k in range(1,2001):
        i=r.integers(len(y),size=96)
        args=F[i],X[i],T[i],W[i],mask[i]
        loss,grad=lossgrad(P,*args)
        if k==1:
            err=0.
            for a,b in zip(P,grad):
                j=np.abs(b).argmax()
                old=a.flat[j]
                a.flat[j]=old+1e-5
                up=lossgrad(P,*args)[0]
                a.flat[j]=old-1e-5
                down=lossgrad(P,*args)[0]
                a.flat[j]=old
                err=max(err,abs((up-down)/2e-5-b.flat[j]))
            assert err<1e-6,err
        if k==1 or k%100==0:trace.append(loss)
        eta=.006 if k<=1500 else .001
        for a,b,u,t in zip(P,grad,m,v):
            u*=.9
            u+=.1*b
            t*=.999
            t+=.001*b*b
            a-=eta*(u/(1-.9**k))/(np.sqrt(t/(1-.999**k))+1e-8)
    return P,trace,err

def run(seed):
    rng=lambda role:np.random.default_rng([34523,seed,role])
    r=rng(1)
    H=np.linalg.qr(r.normal(size=(4,4)))[0]
    side=r.integers(2)
    ids=r.permutation(256)
    pi=r.permutation(12)
    hidden=r.integers(4,size=256)
    readers=np.zeros((256,4,4))
    for j in I:
        readers+=H[j][None,:,None]*(E[maps[:,j]]-H[j]@readers)[:,None,:]
    observed=(H@readers).argmax(2)
    assert np.array_equal(observed,maps)
    def cases(role):
        new=role==3
        ix,o,w,m=np.array(list(itertools.product(ids[192:] if new else ids[:192],I,I,I))).T
        if not new:
            take=((w!=hidden[ix])&(m!=hidden[ix]))==(role==2)
            ix,o,w,m=[a[take] for a in [ix,o,w,m]]
        u=rng(role)
        def port():
            a=pairs[u.choice(pi[8:] if new else pi[:8],len(ix))]
            return np.where(u.integers(2,size=(len(ix),1)),a,a[:,swap])
        return ix,o,w,m,observed[ix],port(),port()
    def encode(w,m,a,p,e):
        u,v=(p,e) if side==0 else (e,p)
        basis=np.concatenate([np.ones((len(a),1,4)),E[u[:,:3]],E[v[:,:3]]],1)
        F=(E[a][:,None,:,:,None]*basis.transpose(0,2,1)[:,:,None,None,:]).reshape(len(a),4,112)
        return F,np.column_stack([H[m],E[w]])
    def panel(a,p):
        return np.take_along_axis(p,a,1)
    def make(c):
        ix,o,w,m,a,p,e=c
        return *encode(w,m,a,p,e),ans(w,m,panel(a,p))
    tr,te,old=[cases(j) for j in (2,3,4)]
    ix,o,w,m,a,p,e=te
    b=panel(a,p)
    fr,damage=fallback(b)
    oracle=dict(constant=1-damage[:,0].mean()/4,adaptive=1-damage.min(1).mean()/4,
                actual_W=1-((row(b,w)==row(b,(w+1)%4))&(row(b,w)!=row(b,fr))).mean(),
                actual_M=1-((row(b,m)==row(b,(m+1)%4))&(row(b,m)!=row(b,fr))).mean())
    dump(out/f'{seed}.oracle.json',oracle)
    f,x,y=make(tr)
    F,X,Y=make(te)
    fo,xo,yo=make(old)
    # Direct E-U goal basis with all four goal payoffs.
    def design(f,x):
        return (f[:,:,None,:]*x[:,None,:,None]).reshape(-1,448)
    V=[ridge(design(f,x[:,sl]),E[y[:,j]].reshape(-1)) for j,sl in [(1,slice(4)),(6,slice(4,8))]]
    def direct(f,x):
        return np.column_stack([design(f,x[:,sl])@v for sl,v in zip([slice(4),slice(4,8)],V)]).reshape(-1,4,2)
    def decisions(q):
        return q[:,:,1]-q[:,:,0]>.25
    n=len(w)
    true=value(Y)>.25
    stale=(m!=w)&(m==o)
    never=(m!=w)&(m!=o)
    coll=(m!=w)&(Y[:,1]==Y[:,6])
    def policy(d):
        motor=(H[np.where(d,w[:,None],m[:,None])]@readers[ix]).argmax(2)
        actions=panel(motor,p)
        assert np.array_equal(actions,np.where(d,Y[:,6,None],Y[:,1,None]))
        return dict(acc=(true==d).mean(),keep=1-d[~true].mean(),write=d[true].mean(),
                    regret=(np.abs(value(Y)-.25)*(true!=d)).mean(),utility=((actions==I)-.25*d).mean())
    def quartets(fn):
        ok=np.ones_like(true)
        changed=ans(w,m,panel(a,p[:,swap]))
        eligible=(changed[:,1]==Y[:,1])[:,None]&((value(changed)>.25)!=true)
        for pp in [p,p[:,swap]]:
            for ee in [e,e[:,swap]]:
                ok&=fn(*encode(w,m,a,pp,ee))==(value(ans(w,m,panel(a,pp)))>.25)
        return {key:dict(count=k.sum(),success=ok[k].mean()) for key,k in
                [('stale',eligible&stale[:,None]),('never',eligible&never[:,None])]}
    def passes(d,h):
        return min(d['acc'],d['write'],d['keep'],*(z['success'] for z in h.values()))>=.95 and d['regret']<=.01
    flat=np.bincount(y[:,1]).argmax()
    hist=(E[b]*(I!=w[:,None])[:,:,None]).sum(1)
    controls=dict(flag=np.where(m==w,1,hist.max(1)/3).mean(),copy=(m==Y[:,1]).mean(),
                  flat=(Y[:,1]==flat).mean(),local=(Y[:,1]==0).mean(),pre=(row(a,m)==Y[:,1]).mean(),
                  external=(row(panel(a,e),m)==Y[:,1]).mean())
    exact=ans(w,(H[m]@H.T).argmax(1),panel(a,np.column_stack([p[:,:3],6-p[:,:3].sum(1)])))
    assert match(exact,Y)==1
    params=dict(H=H,side=side,ids=ids,pi=pi,hidden=hidden,readers=readers,direct=V)
    def dr(F,X):return decisions(direct(F,X))
    dq=quartets(dr)
    dp=policy(dr(F,X))
    direct_edits=[]
    edits=[]
    for j in range(6):
        ww,mm,aa=w.copy(),m.copy(),a.copy()
        v=[ww,mm,*aa.T][j]
        v[:]=(v+1)%4
        fd,xd=encode(ww,mm,aa,p,e)
        yd=ans(ww,mm,panel(aa,p))
        direct_edits.append((dr(fd,xd)==(value(yd)>.25)).mean())
        edits.append((fd,xd,yd))
    stats=dict(oracle=oracle,controls=controls,exact=match(exact,Y),direct=dict(policy=dp,quartets=dq,
        edits=direct_edits,basis_error=np.abs(direct(F,X)-E[Y[:,[1,6]]].transpose(0,2,1)).max(),
        sufficient=passes(dp,dq) and min(direct_edits)>=.99))
    for label in ['joint','reward']:
        joint=label=='joint'
        P,trace,err=train(f,x,y,hidden[tr[0]],seed,joint)
        for name,z in zip('ABQLV',P):params[label+name]=z
        ft,_=state(f,x,P)
        # Training-only analyst regression. No choice or value labels.
        tags=np.column_stack([tr[2],tr[3],y[:,2:6]])
        design0=contrast(tags)
        D=ridge(design0-design0.mean(0),ft-ft.mean(0))
        dual=np.linalg.pinv(D,rcond=1e-8)
        params[label+'D']=D
        params[label+'dual']=dual
        probe=ridge(np.column_stack([ft,np.ones(len(ft))]),E[tags].reshape(len(ft),24))
        params[label+'probe']=probe
        h,s=state(F,X,P)
        def decode(t):return (np.column_stack([t,np.ones(len(t))])@probe).reshape(-1,6,4).argmax(2)
        roles=decode(h)
        probeacc=(roles==np.column_stack([w,m,b])).mean(0)
        z,score=heads(h,s,P)
        def predict(f,x):return heads(*state(f,x,P),P)
        d=score>.25
        pol=policy(d)
        quart=quartets(lambda f,x:predict(f,x)[1]>.25)
        bypass_only=policy(s>.25)
        internal=policy(score-s>.25)
        diag=dict(gradient_error=err,loss=trace,probe=probeacc.tolist(),policy=pol,quartets=quart,
            policy_pass=passes(pol,quart),bypass_alone=bypass_only,internal_alone=internal,
            bypass_rms=np.sqrt((s*s).mean()),causal=[])
        r=rng(6)
        for j,(fd,xd,yd) in enumerate(edits):
            hd,sd=state(fd,xd,P)
            zd,vd=heads(hd,sd,P)
            sl=slice(j*3,j*3+3)
            def proj(t):return (t@dual[:,sl])@D[sl]
            change=proj(hd-h)
            target,vt=heads(h+change,s,P)
            rev,vr=heads(hd-change,sd,P)
            sham,vs=heads(h+random_like(change,r),s,P)
            _,vb=heads(h,sd,P)
            _,vf=heads(hd,s,P)
            k=Y[:,j]!=yd[:,j]
            flip=true!=(value(yd)>.25)
            assert flip.any() and k.any()
            def both(a,b):return ((a>.25)[flip]==(value(yd)>.25)[flip])&((b>.25)[flip]==true[flip])
            def edit(pred):
                return dict(full=match(pred,yd),primary=match(pred[k,j],yd[k,j]),
                    changed=((pred==yd)|(yd==Y)).all(1).mean(),**stable(Y,yd,z,pred))
            dst=value(yd)>.25
            def mediated(q):return ((q>.25)[flip]==dst[flip]).mean()
            role=dict(count=flip.sum(),forward=mediated(vt),reverse=((vr>.25)[flip]==true[flip]).mean(),
                both=both(vt,vr).mean(),sham=mediated(vs),bypass=mediated(vb),whole=mediated(vf),
                choice_stable=((vt>.25)[~flip]==d[~flip]).mean(),
                normalized_residual=np.linalg.norm(hd-h-change)/np.linalg.norm(hd-h))
            # Unconditional training centroid, plus a predicted-panel-only replacement.
            addr=fallback(roles[:,2:])[0] if j<2 else np.zeros(n,int)
            center=proj(ft.mean(0)-h)
            repl=(E[addr,1:]-(design0.mean(0)[sl]+(h-ft.mean(0))@dual[:,sl]))@D[sl]
            for kind,delta in [('centroid',center),('map',repl)]:
                removed,v0=heads(h+delta,s,P)
                rnd,v1=heads(h+random_like(delta,r),s,P)
                back,v2=heads(h+delta+proj(-delta),s,P)
                abl=dict(choice_loss=(d[flip]==true[flip]).mean()-((v0>.25)[flip]==true[flip]).mean(),
                    choice_specific=((v1>.25)[flip]==true[flip]).mean()-((v0>.25)[flip]==true[flip]).mean(),
                    choice_restored=match(v2>.25,d))
                if joint:
                    abl.update(loss=match(z[k,j],Y[k,j])-match(removed[k,j],Y[k,j]),
                       specific=match(rnd[k,j],Y[k,j])-match(removed[k,j],Y[k,j]),
                       restored=match(back,z),**stable(Y,yd,z,removed))
                    independent=[0,2,3,4,5] if j==1 else ([1,2,3,4,5] if j==0 else [0]+[l for l in range(2,6) if l!=j])
                    abl['independent']=match(removed[:,independent],z[:,independent])
                    if j<2:
                        idx=6 if j==0 else 1
                        ties=Y[:,idx]==yd[:,idx]
                        abl['collision_stable']=match(removed[ties,idx],z[ties,idx])
                role[kind]=abl
            if joint:
                role.update(input=edit(zd),transplant=edit(target),reverse_full=match(rev,Y),
                     advantage=match(target[k,j],yd[k,j])-match(sham[k,j],yd[k,j]))
            diag['causal'].append(role)
        cs=diag['causal']
        diag['mediation']=all(c['both']>=.95 and c['forward']-c['sham']>=.40 and c['bypass']<=.05 and
            c['choice_stable']>=.98 and c['centroid']['choice_loss']>=.30 and
            c['centroid']['choice_specific']>=.25 and c['centroid']['choice_restored']>=.99 for c in cs)
        if joint:
            zo,_=predict(fo,xo)
            ext,ve=predict(*encode(w,m,a,p,e[:,swap]))
            diag.update(world=match(z[:,0],w),stale=match(z[stale,:2],Y[stale,:2]),
                never=match(z[never,:2],Y[never,:2]),current=match(z[:,1],Y[:,1]),
                panel=match(z[:,2:6],b),all=match(z,Y),old=match(zo,yo),
                hold=match(row(zo[:,2:6],hidden[old[0]]),row(yo[:,2:6],hidden[old[0]])),
                rewrite=match(z[:,6],Y[:,6]),change=match(z[:,1]!=z[:,6],Y[:,1]!=Y[:,6]),
                collision=match(z[coll,1],z[coll,6]),external=match(ext,z),ext_policy=match(ve>.25,d))
            def good(a):return a['full']>=.90 and min(a['changed'],a['primary'])>=.95 and a['stable']>=.98
            u=diag
            stats['checks']=[u['world']>=.99 and min(u['stale'],u['never'])>=.95,
                u['current']>=.95 and u['panel']>=.90,u['old']>=.90 and u['hold']>=.95,
                u['rewrite']>=.95 and min(u['change'],u['collision'])>=.93,u['all']>=.90,
                u['current']-max(controls.values())>=.15,min(probeacc)>=.95,
                all(good(c['input']) for c in cs) and u['external']>=.99,
                all(good(c['transplant']) for c in cs),min(c['advantage'] for c in cs)>=.40,
                all(c['centroid']['loss']>=.30 and c['centroid']['specific']>=.25 for c in cs),
                min(c['centroid']['stable'] for c in cs)>=.95,u['policy_pass'],u['mediation'],
                u['ext_policy']>=.99 and all(c['reverse_full']>=.90 and c['centroid']['restored']>=.99 for c in cs)]
        stats[label]=diag
    stats['checks'].append(stats['reward']['policy_pass'] and all(a['both']-b['both']>=.15 for a,b in zip(stats['joint']['causal'],stats['reward']['causal'])))
    stats['passed']=all(stats['checks'])
    raw=json.dumps({k:np.asarray(v).tolist() for k,v in params.items()},separators=(',',':'),allow_nan=False).encode()
    (out/f'{seed}.b85').write_bytes(base64.b85encode(zlib.compress(raw,9))+b'\n')
    dump(out/f'{seed}.json',stats)
    return stats

if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir()
    with ProcessPoolExecutor(int(sys.argv[2])) as pool:
        rows=list(pool.map(run,range(3452301,3452317)))
    summary=dict(checks=np.sum([v['checks'] for v in rows],0).tolist(),passed=sum(v['passed'] for v in rows),
                 direct=sum(v['direct']['sufficient'] for v in rows))
    for label in ['joint','reward']:
        group=[v[label] for v in rows]
        summary[label]=dict(policy=sum(v['policy_pass'] for v in group),mediation=sum(v['mediation'] for v in group),
            means={k:np.mean([v['policy'][k] for v in group]) for k in ['acc','write','regret']},
            causal={k:np.mean([[c[k] for c in v['causal']] for v in group],0).tolist() for k in
                   ['both','forward','reverse','sham','bypass','whole','choice_stable','normalized_residual']})
    summary['forecasts']={k:np.mean([v['joint'][k] for v in rows]) for k in
                          ['all','stale','never','current','panel','world','external','old','hold']}
    summary['ablation']={k:np.mean([[c[k]['stable'] for c in v['joint']['causal']] for v in rows],0).tolist()
                         for k in ['centroid','map']}
    dump(out/'summary.json',summary)
    files=sorted(out.iterdir())
    (out/'manifest.sha256').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+x.name+'\n' for x in files))
