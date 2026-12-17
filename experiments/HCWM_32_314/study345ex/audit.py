"""E-X. Decompose frozen gains on all E-W new cases, never train."""
import sys,base64,zlib,json,hashlib
from pathlib import Path
import numpy as np
src=Path('../study345ew')
sys.path.insert(0,str(src.resolve()))
from run import E,I,maps,pairs,swap,ans,value,state,heads,dump
out=Path(sys.argv[1])
out.mkdir()

def audit(seed):
    d=json.loads(zlib.decompress(base64.b85decode((src/'results'/f'{seed}.b85').read_bytes().strip())))
    ref=json.loads((src/'results'/f'{seed}.json').read_text())
    ids=np.array(d['ids'])[192:]
    pi=np.array(d['pi'])[8:]
    H=np.array(d['H'])
    ii,o,w,m=np.indices((64,4,4,4)).reshape(4,-1)
    n=len(w)
    a=maps[ids[ii]]
    r=np.random.default_rng([34523,seed,3])
    def port():
        x=pairs[r.choice(pi,n)]
        return np.where(r.integers(2,size=(n,1)),x,x[:,swap])
    p,e=port(),port()
    def encode(w,m,a,e):
        left,right=(p,e) if d['side']==0 else (e,p)
        basis=np.concatenate([np.ones((n,1,4)),E[left[:,:3]],E[right[:,:3]]],1)
        F=(E[a][:,None,:,:,None]*basis.transpose(0,2,1)[:,:,None,None,:]).reshape(n,4,112)
        X=np.column_stack([H[m],E[w]])
        return F,X,value(ans(w,m,np.take_along_axis(p,a,1)))
    F,X,y=encode(w,m,a,e)
    truth=y>.25
    results={}
    for arm in ['joint','reward']:
        P=[np.array(d[arm+k]) for k in 'ABQLV']
        def path(f,x):
            h,b=state(f,x,P)
            return heads(h,np.zeros_like(b),P)[1],b
        s,b=path(F,X)
        assert np.all((s+b>.25)==truth)
        def solo(z):
            return dict(acc=((z>.25)==truth).mean(),keep=(z[~truth]<=.25).mean(),write=(z[truth]>.25).mean())
        for v,k in [(s,'internal_alone'),(b,'bypass_alone')]:
            assert solo(v)['acc']==ref[arm][k]['acc']
        se,be=path(*encode(w,m,a,e[:,swap])[:2])
        rec=dict(state=solo(s),bypass=solo(b),external=((se+be>.25)==truth).mean(),roles=[])
        for j in range(6):
            ww,mm,aa=w.copy(),m.copy(),a.copy()
            v=[ww,mm,*aa.T][j]
            v[:]=(v+1)%4
            f,x,t=encode(ww,mm,aa,e)
            sd,bd=path(f,x)
            dst=t>.25
            k=dst!=truth
            old=truth[k]
            new=dst[k]
            assert np.all((sd+bd>.25)==dst)
            left=(sd+b>.25)[k]
            right=(s+bd>.25)[k]
            z=ref[arm]['causal'][j]
            assert k.sum()==z['count'] and (left==new).mean()==z['whole'] and (right==new).mean()==z['bypass']
            den=(t-y)[k]
            u=(sd-s)[k]/den
            v=(bd-b)[k]/den
            # Negative control: exhaustive cyclic reassignment of the four goal channels.
            neg=[np.roll(((sd-s),(bd-b)),l,axis=2)[:,k]/den for l in range(1,4)]
            def part(h,h1,ratio,l):
                return dict(mean=ratio.mean(),positive=(ratio>0).mean(),material=(ratio>=.20).mean(),
                    reverse=(ratio<0).mean(),sham=np.mean([a[l].mean() for a in neg]),
                    solo_pair=(((h[k]>.25)==old)&((h1[k]>.25)==new)).mean())
            q=dict(count=k.sum(),state=part(s,sd,u,0),bypass=part(b,bd,v,1),
                   contribution_sum_error=np.abs(u+v-1).max(),
                   shared=((u>=.20)&(v>=.20)).mean(),both_keep=(~left&~right).mean(),
                   both_write=(left&right).mean(),state_follows=((left==new)&(right==old)).mean(),
                   bypass_follows=((left==old)&(right==new)).mean())
            for name,mask in [('stale',(m==o)&(m!=w)),('never',(m!=o)&(m!=w))]:
                h=np.broadcast_to(mask[:,None],k.shape)[k]
                q[name]=dict(count=h.sum(),state=u[h].mean(),bypass=v[h].mean())
            rec['roles'].append(q)
        def evidence(q):
            return q['shared']>=.90 and min(q[k]['mean']-q[k]['sham'] for k in ['state','bypass'])>=.25
        rec['shared_gate']=rec['external']>=.99 and all(evidence(q) for q in rec['roles'])
        rec['conflict_gate']=all(q['both_keep']+q['both_write']>=.90 for q in rec['roles'])
        for pathkey in ['state','bypass']:
            rec[pathkey+'_gate']=min(rec[pathkey]['keep'],rec[pathkey]['write'])>=.95 and min(q[pathkey]['solo_pair'] for q in rec['roles'])>=.95
        results[arm]=rec
    return results

rows={}
for seed in range(3452301,3452317):
    rows[seed]=audit(seed)
    dump(out/'seeds.json',rows)
    print(seed,'verified')
summary={}
for arm in ['joint','reward']:
    g=[a[arm] for a in rows.values()]
    stats={k:sum(int(a[k]) for a in g) for k in ['shared_gate','conflict_gate','state_gate','bypass_gate']}
    for k in ['state','bypass']:
        stats[k]={key:np.mean([v[k][key] for v in g]) for key in ['acc','keep','write']}
        for key in ['mean','material','positive','sham','solo_pair']:
            stats[k][key]=np.mean([[q[k][key] for q in a['roles']] for a in g],0).tolist()
    for k in ['both_keep','both_write','state_follows','bypass_follows','shared']:
        stats[k]=np.mean([[q[k] for q in a['roles']] for a in g],0).tolist()
    summary[arm]=stats
dump(out/'summary.json',summary)
files=sorted(out.iterdir())
(out/'manifest.sha256').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+x.name+'\n' for x in files))
