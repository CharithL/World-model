"""E-Y. No imported fits. CPU NumPy."""
import sys,json,hashlib,zlib,base64,itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

I=np.arange(4)
E=np.eye(4)
maps=np.array(list(itertools.product(I,repeat=4)))
pairs=np.array([p for p in itertools.permutations(I) if p[2]<p[3]])
swap=[0,1,3,2]
def dump(path,d):
    path.write_text(json.dumps(d,sort_keys=True,indent=1,default=lambda x:x.item(),allow_nan=False)+'\n')
def row(a,i):return a[np.arange(len(i)),i]
def acc(a,b):
    assert len(a)>0
    return (a==b).reshape(len(a),-1).all(1).mean()
def ridge(x,y):
    return np.linalg.solve(x.T@x+1e-7*np.eye(x.shape[1]),x.T@y)
def route(h,key):
    r=np.zeros(len(h),int)
    for token in h.T:r=np.where(token//2==key,token%2,r)
    return r
def panel(a,p):return np.take_along_axis(p,a,1)
def truth(w,b,mem,h,key):
    m=row(mem,route(h,key))
    return np.column_stack([w,row(b,m),b,row(b,w)])
def gain(y):return E[y[:,6]]-E[y[:,1]]
def trace(h,P,train=False):
    R,C=P[:2]
    u=1/(1+np.exp(-R))
    z=[np.zeros((len(h),6))]
    for t in h.T:z.append(z[-1]*u[t]+C[t])
    if train:return z,u
    return z[-1]
def design(x,z):
    return (x[:,:,None]*np.column_stack([z,np.ones(len(z))])[:,None,:]).reshape(len(x),84)
def evalnet(f,x,z,P,U):
    R,C,A,B,D,V=P
    t=design(x,z)
    b=f@A
    q=f@B
    a=(t@D).reshape(-1,4,2)
    read=b@a
    val=(q@(t@V)[:,:,None])[:,:,0]
    return np.column_stack([(x[:,8:]@U).argmax(1),read[:,:,0].argmax(1),b.argmax(1),read[:,:,1].argmax(1)]),val
def grad(P,f,x,h,b0,mask,y,g,joint):
    R,C,A,B,D,V=P
    n=len(x)
    zs,u=trace(h,P,True)
    t=design(x,zs[-1])
    b=f@A
    q=f@B
    a=(t@D).reshape(n,4,2)
    v=(t@V)[:,:,None]
    dr=(b@a-y)*joint
    db=(b-b0)*mask*joint
    dv=q@v-g
    loss=sum((r*r).sum() for r in [dr,db,dv])/(2*n)
    dr/=n
    db/=n
    dv/=n
    dA=f.reshape(-1,28).T@(db+dr@a.transpose(0,2,1)).reshape(-1)
    dB=f.reshape(-1,28).T@(dv@v.transpose(0,2,1)).reshape(-1)
    da=(b.transpose(0,2,1)@dr).reshape(n,8)
    dw=(q.transpose(0,2,1)@dv).reshape(n,4)
    dt=(da@D.T+dw@V.T).reshape(n,12,7)
    dz=(dt[:,:,:6]*x[:,:,None]).sum(1)
    dR=np.zeros_like(R)
    dC=np.zeros_like(C)
    for i in range(h.shape[1]-1,-1,-1):
        j=h[:,i]
        np.add.at(dC,j,dz)
        np.add.at(dR,j,dz*zs[i])
        dz=dz*u[j]
    return loss,[dR*u*(1-u),dC,dA,dB,t.T@da,t.T@dw]
def train(seed,f,x,h,y,held,joint):
    rng=np.random.default_rng([34525,seed,5])
    P=[rng.normal(mu,sd,size=shape) for mu,sd,shape in [(0,.15,(8,6)),(0,.15,(8,6)),(0,.16,28),(0,.16,28),(0,.12,(84,8)),(0,.12,(84,4))]]
    data=[f,x,h,E[y[:,2:6]].transpose(0,2,1),(I!=held[:,None])[:,None,:],
          E[y[:,[1,6]]].transpose(0,2,1),gain(y)[:,:,None]]
    m=[np.zeros_like(a) for a in P]
    v=[np.zeros_like(a) for a in P]
    hist=[]
    for k in range(1,2401):
        ix=rng.integers(len(y),size=96)
        args=[a[ix] for a in data]+[joint]
        loss,ds=grad(P,*args)
        if k==1:
            err=0.
            for a,d in zip(P,ds):
                j=np.abs(d).argmax()
                old=a.flat[j]
                a.flat[j]=old+1e-5
                hi=grad(P,*args)[0]
                a.flat[j]=old-1e-5
                lo=grad(P,*args)[0]
                a.flat[j]=old
                err=max(err,abs((hi-lo)/2e-5-d.flat[j]))
            assert err<1e-6
        if k==1 or k%200==0:hist.append(loss)
        for a,d,l,s in zip(P,ds,m,v):
            l*=.9
            l+=.1*d
            s*=.999
            s+=.001*d*d
            a-=(.012 if k<=2000 else .003)*(l/(1-.9**k))/(np.sqrt(s/(1-.999**k))+1e-8)
    return P,hist,err
def metrics(y,d):
    t=gain(y)>.25
    return dict(accuracy=(t==d).mean(),keep=1-d[~t].mean(),write=d[t].mean(),
                regret=(np.abs(gain(y)-.25)*(d!=t)).mean())
def good(d):
    return min(d['accuracy'],d['keep'],d['write'])>=.95 and d['regret']<=.01
def noise(x,r):
    z=r.normal(size=x.shape)
    return z*(np.linalg.norm(x,axis=1)/np.linalg.norm(z,axis=1))[:,None]

def run(seed):
    gen=lambda j:np.random.default_rng([34525,seed,j])
    rng=gen(1)
    H=np.linalg.qr(rng.normal(size=(4,4)))[0]
    ids=rng.permutation(256)
    pi=rng.permutation(12)
    hide=rng.integers(4,size=256)
    side,key=rng.integers(2),rng.integers(4)
    readers=np.zeros((256,4,4))
    for j in I:readers+=H[j][None,:,None]*(E[maps[:,j]]-H[j]@readers)[:,None,:]
    prior=(H@readers).argmax(2)
    assert np.array_equal(prior,maps)
    def raw(w,mem,a,p,e):
        ports=[p,e] if side==0 else [e,p]
        basis=np.concatenate([np.ones((len(a),1,4))]+[E[v[:,:3]] for v in ports],1)
        f=(E[a][:,None,:,:,None]*basis.transpose(0,2,1)[:,:,None,None,:]).reshape(-1,4,4,28)
        return f,np.column_stack([H[mem].reshape(len(a),8),E[w]])
    def cases(role):
        new=role==3
        ix,o,w,m=np.array(list(itertools.product(ids[192:] if new else ids[:192],I,I,I))).T
        if not new:
            k=((w!=hide[ix])&(m!=hide[ix]))==(role==2)
            ix,o,w,m=[a[k] for a in (ix,o,w,m)]
        n=len(w)
        r=gen(role)
        def port():
            a=pairs[r.choice(pi[8:] if new else pi[:8],n)]
            return np.where(r.integers(2,size=(n,1)),a,a[:,swap])
        p,e=port(),port()
        a=prior[ix]
        u=np.arange(n)
        if new:
            h=2*(key+r.integers(1,4,(n,8)))%8+r.integers(2,size=(n,8))
            pivot=r.integers(2,5,n)
            first=r.integers(2,size=n)
            h[u,pivot-1]=2*key+first
            h[u,pivot]=2*(key^1)+1-first
            hh=h.copy()
            hh[u,pivot]=2*key+1-first
            ext=h.copy()
            ext[:,-1]=2*(key^2)+h[:,-1]%2
            h[:,-1]=2*(key^3)+h[:,-1]%2
            hh[:,-1]=h[:,-1]
        else:
            h=r.integers(8,size=(n,4))
            h[:,0]=2*key+r.integers(2,size=n)
        k=route(h,key)
        other=(m+r.integers(1,4,size=n))%4
        if role==2:
            other=np.where(other==hide[ix],(other+1+(other+1-m==0))%4,other)
            other=np.where(other==m,(other+1)%4,other)
            assert ((other!=m)&(other!=hide[ix])).all()
        mem=np.empty((n,2),int)
        mem[u,k]=m
        mem[u,1-k]=other
        if new:
            h=np.vstack([h,hh])
            he=h.copy()
            he[:,-1]=np.tile(ext[:,-1],2)
            ix,o,w,mem,a,p,e=[np.concatenate([t,t]) for t in [ix,o,w,mem,a,p,e]]
            assert (route(h,key)==route(he,key)).all()
        else:he=h
        return ix,o,w,mem,a,p,e,h,he
    tr,te,old=[cases(j) for j in [2,3,4]]
    ix,o,w,mem,a,p,e,h,he=te
    n=len(w)
    rev=np.roll(np.arange(n),n//2)
    k=route(h,key)
    m=row(mem,k)
    b=panel(a,p)
    y=truth(w,b,mem,h,key)
    dest=y[rev]
    flip=(gain(y)>.25)!=(gain(dest)>.25)
    change=y[:,1]!=dest[:,1]
    stale=(m==o)&(m!=w)
    never=(m!=o)&(m!=w)
    assert (k[rev]!=k).all() and (mem==mem[rev]).all()
    bound=dict(no_ack_current=1-change.mean()/2,no_ack_choice=1-flip.mean()/2,
               no_ack_flips=.5,no_ack_both=0,full=1,flip_count=flip.sum(),pairs=n//2)
    dump(out/f'{seed}.bounds.json',bound)
    f,x=raw(w,mem,a,p,e)
    _,_,wt,mt,at,pt,et,ht,_=tr
    ft,xt=raw(wt,mt,at,pt,et)
    yt=truth(wt,panel(at,pt),mt,ht,key)
    _,_,wo,mo,ao,po,eo,ho,_=old
    fo,xo=raw(wo,mo,ao,po,eo)
    yo=truth(wo,panel(ao,po),mo,ho,key)
    U=ridge(E[wt],E[wt])
    # Structural reward baseline. Enumerate which token accepts writes and which port acts.
    # Regress rewards directly on memory-code x emitted-action matches and world x matches.
    def dv(w,mem,a,p,e,h,tag,port):
        pulses=([p,e] if side==0 else [e,p])[port][:,:3]
        resp=panel(a,np.column_stack([pulses,6-pulses.sum(1)]))
        obs=np.column_stack([H[row(mem,route(h,tag))],E[w]])
        return (obs[:,None,:,None]*E[resp].transpose(0,2,1)[:,:,None,:]).reshape(-1,32)
    direct=[]
    for tag,port in itertools.product(I,range(2)):
        Z=dv(wt,mt,at,pt,et,ht,tag,port)
        V=ridge(Z,gain(yt).reshape(-1))
        direct.append((np.mean((Z@V-gain(yt).reshape(-1))**2),tag,port,V))
    _,tag,port,V=min(direct,key=lambda a:a[0])
    def directval(w,mem,a,p,e,h):return (dv(w,mem,a,p,e,h,tag,port)@V).reshape(-1,4)
    dr=directval(w,mem,a,p,e,h)>.25
    exact=truth(w,panel(a,p), (H[mem]@H.T).argmax(2),h,key)
    assert acc(exact,y)==1
    ctrl=dict(exact=acc(exact,y),copy=(m==y[:,1]).mean(),last=(row(b,row(mem,h[:,-1]%2))==y[:,1]).mean(),
              flat=(y[:,1]==np.bincount(yt[:,1]).argmax()).mean(),
              external=(row(panel(a,e),m)==y[:,1]).mean(),pre=(row(a,m)==y[:,1]).mean(),
              reward=metrics(y,dr),parser_mse=[d[0] for d in direct],reward_tag=tag,reward_port=port)
    def both(d,mask):
        ok=d==(gain(y)>.25)
        assert mask.any()
        return (ok&ok[rev])[mask].mean()
    ctrl['reward_both']=both(dr,flip)
    ctrl['reward_external']=acc(dr,directval(w,mem,a,p,e,he)>.25)
    ctrl['sufficient']=good(ctrl['reward']) and ctrl['reward_both']>=.95 and ctrl['reward_external']>=.99
    # Fully fitted additive control with two private paths and no update interaction.
    def additive(mem,w,b):
        z=np.column_stack([H[mem].reshape(len(w),8),E[w]])
        return (z[:,None,:,None]*E[b].transpose(0,2,1)[:,:,None,:]).reshape(-1,48)
    add=ridge(additive(mt,wt,panel(at,pt)),gain(yt).reshape(-1))
    dd0=(additive(mem,w,b)@add).reshape(n,4)>.25
    ctrl.update(additive=metrics(y,dd0),additive_both=both(dd0,flip))
    palette,codes=np.unique(readers,return_inverse=True)
    assert np.array_equal(palette[codes].reshape(readers.shape),readers)
    params=dict(add=add,reader_palette=palette,reader_codes=codes.reshape(-1),H=H,ids=ids,pi=pi,hide=hide,side=side,key=key,U=U,reward=np.stack([d[3] for d in direct]))
    result=dict(bounds=bound,controls=ctrl)
    for label in ['joint','reward']:
        joint=label=='joint'
        P,loss,err=train(seed,ft,xt,ht,yt,hide[tr[0]],joint)
        for name,par in zip('RCABDV',P):params[label+name]=par
        partial=out/f"{seed}.partial.b85"
        partial.write_bytes(base64.b85encode(zlib.compress(json.dumps({k:np.asarray(v).tolist() for k,v in params.items()}).encode(),9))+b"\n")
        z=trace(h,P)
        zt=trace(ht,P)
        # Contrast derived from fit reader actions, restricted to discriminable proposals.
        alt=panel(mt,panel(at,pt))
        g0=(alt[:,0]==yt[:,1])&(alt[:,1]!=yt[:,1])
        g1=(alt[:,1]==yt[:,1])&(alt[:,0]!=yt[:,1])
        diff=zt[g1].mean(0)-zt[g0].mean(0)
        unit=diff/np.linalg.norm(diff)
        center=zt.mean(0)
        params[label+'unit']=unit
        params[label+'center']=center
        def project(x):return (x@unit)[:,None]*unit
        def read(z,f=f,x=x):
            a,v=evalnet(f,x,z,P,U)
            return a,v>.25
        pred,d=read(z)
        pol=metrics(y,d)
        # Real closed-loop checks for every offered goal, before any edits.
        store=H[np.where(d,w[:,None],m[:,None])]
        action=panel((store@readers[ix]).argmax(2),p)
        assert np.array_equal(action,np.where(d,y[:,6,None],y[:,1,None]))
        ef,ed=read(trace(he,P))
        _,static=read(np.broadcast_to(center,z.shape))
        _,short=read(trace(h[:,-1:],P))
        rng=gen(6)
        delta=project(z[rev]-z)
        drop=project(center-z)
        zp,dp=read(z+delta)
        sham,ds=read(z+noise(delta,rng))
        rem,dd=read(z+drop)
        random,drand=read(z+noise(drop,rng))
        rescue,back=read(z+drop+project(-drop))
        def flipped(q):
            ok=q==(gain(dest)>.25)
            return (ok&ok[rev])[flip].mean()
        def rawacc(q):return (q==(gain(y)>.25))[flip].mean()
        gm=dict(loss=loss,grad_error=err,policy=pol,static=metrics(y,static),short=metrics(y,short),
            static_both=both(static,flip),short_both=both(short,flip),whole=both(d,flip),
            stale=both(d,flip&stale[:,None]),never=both(d,flip&never[:,None]),
            external=acc(d,ed),transplant=flipped(dp),sham=flipped(ds),unchanged=(d[~flip]==dp[~flip]).mean(),
            removal_loss=rawacc(d)-rawacc(dd),specific=rawacc(drand)-rawacc(dd),rescue=acc(d,back),
            switch=[])
        for j in range(2):
            mm=mem.copy()
            mm[:,j]=(mm[:,j]+1)%4
            znew,dnew=read(z,*raw(w,mm,a,p,e))
            yy=truth(w,b,mm,h,key)
            active=k==j
            mask=(gain(yy)>.25)!=(gain(y)>.25)
            ok=(dnew==(gain(yy)>.25))&(d==(gain(y)>.25))
            q=dict(affected=ok[mask].mean(),inactive=acc(d[~active],dnew[~active]),
                   flip_count=mask.sum(),unchanged=(dnew[~mask]==d[~mask]).mean())
            if joint:
                q.update(full=acc(znew,yy),changed=acc(znew[yy[:,1]!=y[:,1],1],yy[yy[:,1]!=y[:,1],1]),
                    protected=((yy!=y)|(pred==znew)).all(1).mean(),inactive_all=acc(znew[~active],pred[~active]))
            gm['switch'].append(q)
        gm['policy_pass']=good(pol) and min(gm['stale'],gm['never'],gm['whole'])>=.95 and gm['external']>=.99
        gm['causal']=gm['transplant']>=.95 and gm['transplant']-gm['sham']>=.40 and gm['unchanged']>=.98 and gm['removal_loss']>=.30 and gm['specific']>=.25 and gm['rescue']>=.99 and all(v['affected']>=.95 and v['inactive']>=.99 and v['unchanged']>=.98 for v in gm['switch'])
        if joint:
            pr,od=read(trace(ho,P),fo,xo)
            cf=(m!=w)&(y[:,1]==y[:,6])
            gm.update(world=acc(pred[:,0],w),all=acc(pred,y),old=acc(pr,yo),
                held=acc(row(pr[:,2:6],hide[old[0]]),row(yo[:,2:6],hide[old[0]])),
                current=acc(pred[:,1],y[:,1]),panel=acc(pred[:,2:6],b),repair=acc(pred[:,6],y[:,6]),
                stale_read=acc(pred[stale,:2],y[stale,:2]),never_read=acc(pred[never,:2],y[never,:2]),
                change=acc(pred[:,1]!=pred[:,6],y[:,1]!=y[:,6]),collision=acc(pred[cf,1],pred[cf,6]),
                external_read=acc(ef,pred),route_full=acc(zp,dest),route_primary=acc(zp[change,1],dest[change,1]),
                route_adv=acc(zp[change,1],dest[change,1])-acc(sham[change,1],dest[change,1]),
                route_preserved=((y!=dest)|(zp==pred)).all(1).mean(),
                loss_primary=acc(pred[change,1],y[change,1])-acc(rem[change,1],y[change,1]),
                specific_primary=acc(random[change,1],y[change,1])-acc(rem[change,1],y[change,1]),
                removal_stable=((y!=dest)|(rem==pred)).all(1).mean(),restore=acc(pred,rescue))
            u=gm
            result['checks']=[u['world']>=.99 and min(u['stale_read'],u['never_read'])>=.95,
                u['current']>=.95 and u['panel']>=.90 and u['all']>=.90,
                u['old']>=.90 and u['held']>=.95,
                u['repair']>=.95 and min(u['change'],u['collision'])>=.93,
                u['current']-max(bound['no_ack_current'],*(ctrl[v] for v in ['copy','last','flat','external','pre']))>=.15,
                u['external_read']>=.99 and all(v['full']>=.90 and v['changed']>=.95 and v['protected']>=.98 and v['inactive_all']>=.99 for v in u['switch']),
                u['route_full']>=.90 and u['route_primary']>=.95 and u['route_adv']>=.40 and u['route_preserved']>=.98,
                u['loss_primary']>=.30 and u['specific_primary']>=.25 and u['removal_stable']>=.95 and u['restore']>=.99,
                u['policy_pass'],u['causal']]
        result[label]=gm
    result['checks'].append(result['reward']['policy_pass'] and result['joint']['transplant']-result['reward']['transplant']>=.15)
    result['passed']=all(result['checks'])
    raw=json.dumps({k:np.asarray(v).tolist() for k,v in params.items()},allow_nan=False,separators=(',',':')).encode()
    (out/f'{seed}.b85').write_bytes(base64.b85encode(zlib.compress(raw,9))+b'\n')
    dump(out/f'{seed}.json',result)
    partial.unlink()
    return result

if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir()
    with ProcessPoolExecutor(int(sys.argv[2])) as pool:
        rows=list(pool.map(run,range(3452501,3452517)))
    summary=dict(checks=np.sum([r['checks'] for r in rows],0).tolist(),passed=sum(r['passed'] for r in rows),
                 direct=sum(r['controls']['sufficient'] for r in rows))
    for arm in ['joint','reward']:
        g=[r[arm] for r in rows]
        summary[arm]=dict(policy=sum(r['policy_pass'] for r in g),causal=sum(r['causal'] for r in g),
            combined=sum(r['policy_pass'] and r['causal'] for r in g),
            means={k:np.mean([r[k] for r in g]) for k in ['whole','stale','never','static_both','short_both','transplant','sham','external','specific','removal_loss','unchanged']},
            choices={k:np.mean([r['policy'][k] for r in g]) for k in ['accuracy','keep','write','regret']})
    summary['forecast']={k:np.mean([r['joint'][k] for r in rows]) for k in ['world','all','old','current','panel','stale_read','never_read','route_full','route_primary','route_adv','removal_stable']}
    dump(out/'summary.json',summary)
    files=sorted(out.iterdir())
    (out/'manifest.sha256').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+x.name+'\n' for x in files))
