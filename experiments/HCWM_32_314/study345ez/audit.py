"""Frozen pointer substitution. Only reads E-Y inputs."""
import numpy as np
import sys,json,base64,zlib,hashlib
from pathlib import Path
src=Path('../study345ey')
sys.path.insert(0,str(src.resolve()))
from run import I,E,maps,pairs,swap,route,trace,truth,gain,panel,evalnet,acc,dump
out=Path(sys.argv[1])
out.mkdir()

def audit(seed):
    d=json.loads(zlib.decompress(base64.b85decode((src/'results'/f'{seed}.b85').read_bytes().strip())))
    ref=json.loads((src/'results'/f'{seed}.json').read_text())
    tag=ref['controls']['reward_tag']
    key=d['key']
    H=np.array(d['H'])
    pi=np.array(d['pi'])
    def histories(role,n):
        r=np.random.default_rng([34525,seed,role])
        def port():
            p=pairs[r.choice(pi[8:] if role==3 else pi[:8],n)]
            return np.where(r.integers(2,size=(n,1)),p,p[:,swap])
        p,e=port(),port()
        if role==2:
            h=r.integers(8,size=(n,4))
            h[:,0]=2*key+r.integers(2,size=n)
            return h
        h=2*(key+r.integers(1,4,(n,8)))%8+r.integers(2,size=(n,8))
        j=r.integers(2,5,n)
        first=r.integers(2,size=n)
        idx=np.arange(n)
        h[idx,j-1]=2*key+first
        h[idx,j]=2*(key^1)+1-first
        h[:,-1]=2*(key^3)+h[:,-1]%2
        hh=h.copy()
        hh[idx,j]=2*key+1-first
        return p,e,np.vstack([h,hh]),first,r.integers(1,4,size=n)
    ht=histories(2,6912)
    ix,o,w,m=np.indices((64,4,4,4)).reshape(4,-1)
    a=maps[np.array(d['ids'])[192:][ix]]
    p,e,h,first,inc=histories(3,len(w))
    mem=np.column_stack([m,(m+inc)%4])
    mem[first==1]=mem[first==1,::-1]
    o,w,a,p,e,mem=[np.concatenate([x,x]) for x in (o,w,a,p,e,mem)]
    u,v=(p,e) if d['side']==0 else (e,p)
    basis=np.concatenate([np.ones((len(a),1,4)),E[u[:,:3]],E[v[:,:3]]],1)
    F=(E[a][:,None,:,:,None]*basis.transpose(0,2,1)[:,:,None,None,:]).reshape(-1,4,4,28)
    b=panel(a,p)
    r=route(h,tag)
    truepath=route(h,key)
    twin=np.roll(np.arange(len(h)),len(h)//2)
    y=truth(w,b,mem,h,key)
    flips=(gain(y)>.25)!=(gain(y[twin])>.25)
    assert flips.sum()==ref['bounds']['flip_count']
    results=dict(pointer_accuracy=(r==truepath).mean())
    for arm in ['joint','reward']:
        joint=arm=='joint'
        P=[np.array(d[arm+k]) for k in 'RCABDV']
        z=trace(h,P)
        train=trace(ht,P)
        center=np.array(d[arm+'center'])
        unit=np.array(d[arm+'unit'])
        assert np.allclose(center,train.mean(0),rtol=0,atol=1e-12)
        template=np.array([train[route(ht,tag)==k].mean(0) for k in range(2)])
        comp=((z-center)@unit)[:,None]*unit
        methods=dict(full=z,bit=template[r],wrong=template[1-r],constant=np.broadcast_to(center,z.shape),
                     projection=center+comp,residual=z-comp)
        rec=dict(templates=template.tolist())
        for j in [-1,0,1]:
            mm=mem.copy()
            if j>=0:mm[:,j]=(mm[:,j]+1)%4
            x=np.column_stack([H[mm].reshape(len(mm),8),E[w]])
            yt=truth(w,b,mm,h,key)
            target=gain(yt)>.25
            k=target!=target[twin]
            changed=yt[:,1]!=yt[twin,1]
            assert k.any() and changed.any()
            for name,rep in methods.items():
                pred,score=evalnet(F,x,rep,P,np.array(d['U']))
                dec=score>.25
                if name=='full':
                    baseline=score
                    fullpred=pred
                    assert j>=0 or np.array_equal(dec,target)
                both=(dec==target)&(dec[twin]==target[twin])
                vals=dict(choices=(dec==target).mean(),paired=both[k].mean(),
                    same_policy=acc(dec,baseline>.25),max_gain_error=np.abs(score-baseline).max(),
                    rmse=np.sqrt(np.mean((score-baseline)**2)))
                if joint:
                    vals.update(all=acc(pred,yt),same_forecast=acc(pred,fullpred),
                                current=acc(pred[changed,1],yt[changed,1]))
                if j==-1:
                    vals['reverse']=((dec==target[twin])&(dec[twin]==target))[k].mean()
                    if joint:vals['reverse_full']=acc(pred,yt[twin])
                    if name=='residual':
                        assert (dec[k]==target[k]).mean()==1-ref[arm]['removal_loss']
                        if joint:assert vals['current']==1-ref[arm]['loss_primary']
                rec.setdefault(name,[]).append(vals)
        for name in methods:
            rec[name+'_exact']=all(v['same_policy']==1 and (not joint or v['same_forecast']==1) for v in rec[name])
        rec['continuous']=max(q['max_gain_error'] for q in rec['bit'])<=1e-6
        rec['reversal']=rec['wrong'][0]['reverse']>=.95 and (not joint or rec['wrong'][0]['reverse_full']>=.90)
        rec['sufficient']=rec['bit_exact'] and rec['reversal'] and rec['constant'][0]['paired']==0
        results[arm]=rec
    return results

rows={}
for seed in range(3452501,3452517):
    rows[seed]=audit(seed)
    dump(out/'seeds.json',rows)
    print(seed,'verified')
summary={}
for arm in ['joint','reward']:
    group=[x[arm] for x in rows.values()]
    stat={k:sum(int(q[k]) for q in group) for k in ['sufficient','bit_exact','continuous','reversal','projection_exact','residual_exact']}
    for name in ['full','bit','wrong','constant','projection','residual']:
        stat[name]={k:np.mean([q[name][0][k] for q in group]) for k in group[0][name][0]}
    stat['worst_gain_error']=max(v['max_gain_error'] for q in group for v in q['bit'])
    summary[arm]=stat
dump(out/'summary.json',summary)
files=sorted(out.iterdir())
(out/'manifest.sha256').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+x.name+'\n' for x in files))
