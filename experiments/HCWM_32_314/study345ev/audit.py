"""Frozen E-U audit. No fitting, no sampling."""
from pathlib import Path
import itertools as it
import base64, zlib, json, hashlib, sys
import numpy as np

src=Path('../study345eu/results')
out=Path(sys.argv[1])
out.mkdir()
i=np.arange(4)
eye=np.eye(4)
maps=np.array(list(it.product(i,repeat=4)))
perms=np.array(list(it.permutations(i)))
pairs=perms[perms[:,2]<perms[:,3]]
U=perms.T/3.
def write(file,obj):
    (out/file).write_text(json.dumps(obj,sort_keys=True,indent=1,allow_nan=False)+'\n')

# Protected current (M removal) or rewrite (W removal) if +1 collides.
collide=maps==maps[:,[1,2,3,0]]
damage=((maps[:,:,None]!=maps[:,None,:]) & collide[:,:,None]).sum(axis=1)
best=damage.min(1)
write('bounds.json',dict(fixed=(1-damage.mean(0)/4).tolist(),adaptive=float(1-best.mean()/4),
    unavoidable_maps=int((best>0).sum()),by_map=damage.tolist()))
def audit(seed):
    d=json.loads(zlib.decompress(base64.b85decode((src/f'{seed}.b85').read_bytes().removesuffix(bytes([10])))))
    f=json.loads((src/f'{seed}.json').read_text())
    ids=np.array(d['ids'])[192:]
    ph=pairs[np.array(d['pi'])[8:]]
    ps=np.vstack((ph,ph[:,[0,1,3,2]]))
    stable=1-damage[ids,0].mean()/4
    observed=[v['removal']['stable'] for v in f['causal'][:2]]
    # Score for each address separately, then expand the Cartesian product.
    mi,pi,ei=np.indices((64,8,8)).reshape(3,-1)
    a=maps[ids[mi]]
    p,e=ps[pi],ps[ei]
    motor=np.take_along_axis(p,a,1)
    ports=[p,e] if d['side']==0 else [e,p]
    pulses=np.concatenate([eye[x[:,:3]] for x in ports],1)
    basis=np.concatenate((np.ones((len(a),1,4)),pulses),1)
    # Contract code, prior row, old command, pulse match and fitted coefficients.
    Q=[]
    for code,v in zip([np.array(d['H']),eye],d['V']):
        tensor=np.array(v).reshape(4,4,4,7)
        Q.append(np.einsum('md,nij,nkg,dijk->nmg',code,eye[a],basis,tensor,optimize=True))
    err=[float(np.abs(q-eye[motor]).max()) for q in Q]
    x,m,w=np.indices((len(a),4,4)).reshape(3,-1)
    current=motor[x,m]
    repair=motor[x,w]
    delta=(Q[1][x,w]-Q[0][x,m])@U
    exact=U[repair]-U[current]
    favorite=U.argmax(0)
    shortcut=(repair[:,None]==favorite)&(current[:,None]!=favorite)
    prices=[]
    for c in [.125,.375,.75]:
        y=exact>c
        h=delta>c
        def metrics(z):
            return dict(accuracy=float((z==y).mean()),worst_order=float((z==y).mean(0).min()),
                        regret=float(np.where(z!=y,np.abs(exact-c),0).mean()),
                        errors=int((z!=y).sum()))
        prices.append(dict(cost=c,rate=float(y.mean()),direct=metrics(h),favorite=metrics(shortcut)))
    result=dict(seed=seed,observed=observed,predicted=float(stable),
        explained=bool(all(v==stable for v in observed)),basis_error=err,
        max_difference_error=float(np.abs(exact-delta).max()),prices=prices,
        sufficient=bool(max(err)<=1e-6 and all(r['direct']['errors']==0 for r in prices)))
    print(seed,result['explained'],result['sufficient'],max(err),flush=True)
    return result

rows=[]
for seed in range(3452101,3452117):
    rows.append(audit(seed))
    write('seeds.json',rows)
write('summary.json',dict(explained=sum(x['explained'] for x in rows),
    sufficient=sum(x['sufficient'] for x in rows),
    largest_basis_error=max(max(x['basis_error']) for x in rows),
    largest_delta_error=max(x['max_difference_error'] for x in rows),
    means=[{k:float(np.mean([x['prices'][j][k]['accuracy'] for x in rows])) for k in ['direct','favorite']} for j in range(3)]))
files=sorted(out.iterdir())
(out/'manifest.sha256').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+x.name+'\n' for x in files))
