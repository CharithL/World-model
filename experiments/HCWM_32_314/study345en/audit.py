"""Exhaustive interference audit with integer scores in units of 1/200."""
import numpy as np
from itertools import permutations,product
from pathlib import Path
import csv
import hashlib
import sys


def save(p,rows):
    with p.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    maps=np.array(list(permutations(range(4))))
    profiles=np.array(list(product((2,7),repeat=4))) # tenths
    phi=np.column_stack((np.ones(4,int),np.eye(4,dtype=int)))
    eye=np.eye(4,dtype=int);k=np.arange(4)
    rows=[];by_map=[];pre_ok=True;forward_ok=True;unique=True
    a,u,t,w,m=np.indices((24,4,4,4,4)).reshape(5,-1)
    i=np.arange(len(a))
    def expected(p):
        return np.maximum(p,.75)
    def conditional(correct,mask):
        return np.einsum('npk,np->nk',correct,mask.astype(float))/8
    for rate in (3,6,9): # twentieths
        outputs=[];new_w=[];train_margins=[]
        for marg in profiles:
            # Before learning, the common weight row is zero.
            theta=np.zeros((24,5,4),int)
            theta[:,1:]=eye[maps]*marg[None,:,None]
            base=phi@theta
            pre_ok&=np.array_equal(base.argmax(2),maps)
            # Each (mapping, training input, target) receives its own SGD step.
            p0,u0,t0=np.indices((24,4,4)).reshape(3,-1)
            residual=10*eye[t0]-base[p0,u0]
            learned=20*theta[p0]+rate*phi[u0,:,None]*residual[:,None,:]
            scores=phi@learned
            unique&=bool(((scores==scores.max(2,keepdims=True)).sum(2)==1).all())
            acted=scores.argmax(2).reshape(24,4,4,4)
            alt=20*base[p0]+rate*(phi[u0]@phi.T)[:,:,None]*residual[:,None,:]
            forward_ok&=np.array_equal(scores,alt)
            outputs.append(acted[a,u,t,m])
            new_w.append(acted[a,u,t,w])
            train_margins.append(marg[u])
        r=np.stack(outputs,axis=1);world=np.stack(new_w,axis=1)
        low=np.stack(train_margins,axis=1)==2
        labels=eye[r];prob=labels.mean(1)
        lo=conditional(labels,low);hi=conditional(labels,~low)
        ok=r==world
        keep=ok.mean(1)
        keep_lo=(ok&low).sum(1)/8
        keep_hi=(ok&~low).sum(1)/8
        # Independent profiles agree with probability sum_y p_y^2.
        flip=np.arange(16)[None,:]^(1<<(3-m[:,None]))
        counter=np.take_along_axis(r,flip,axis=1)
        other=np.take_along_axis(world,flip,axis=1)
        metrics=dict(public=prob.max(1),trained_margin=(lo.max(1)+hi.max(1))/2,
          external=(prob**2).sum(1),unchanged=(r==maps[a,m,None]).mean(1),
          target_copy=(r==t[:,None]).mean(1),full=np.ones(len(a)),
          repair_public=expected(keep),
          repair_trained=(expected(keep_lo)+expected(keep_hi))/2,
          repair_full=.75+.25*keep,
          repair_external=keep*keep+(1-keep)*.75,
          repair_old=np.where(w==m,keep,.75),
          flip_reader=(r!=counter).mean(1),flip_world=(world!=other).mean(1))
        for name,mask in [('all',w>=0),('never',m!=w),
                          ('interference',(w!=m)&(w!=u)&(m!=u))]:
            def stats(z):
                return dict(rate=rate/20,panel=name,n=16*int(z.sum()),
                    **{key:float(v[z].mean()) for key,v in metrics.items()})
            rows.append(stats(mask))
            for j in range(24):
                by_map.append(dict(mapping=j,permutation=''.join(map(str,maps[j])),**stats(mask&(a==j))))
    for name in ('all','never','interference'):
        part=[q for q in rows if q['panel']==name]
        rows.append(dict(rate='pooled',panel=name,n=sum(q['n'] for q in part),
                    **{key:float(np.mean([q[key] for q in part])) for key in metrics}))
    save(out/'panels.csv',rows)
    for rate in (.15,.30,.45):
        save(out/f'maps{int(rate*100)}.csv',[r for r in by_map if r['rate']==rate])
    h=rows[-1];eps=1e-12
    checks=[]
    def check(label,ok):
        checks.append(dict(id=len(checks)+1,criterion=label,decision='PASS' if ok else 'FAIL'))
        print(len(checks),label,checks[-1]['decision'])
    check('Pre-update choices',pre_ok)
    check('Full counts',rows[-3]['n']==24*16*4**4*3 and h['n']==24*16*4*4*3*2*3)
    check('Public gain',1-h['public']>=.10-eps)
    check('Local training margin gain',1-h['trained_margin']>=.08-eps)
    check('External gain',1-h['external']>=.10-eps)
    check('Repair value',h['repair_full']-h['repair_public']>=.025-eps)
    check('Private margin changes response',h['flip_reader']>=.20-eps)
    check('No off-target changes',h['flip_world']<=eps)
    check('Forward score identity',forward_ok)
    check('Conditioning bound',all(z['public']<=z['trained_margin']+eps for z in rows))
    check('External value bound',all(z['repair_external']<=z['repair_public']+eps for z in rows))
    check('No ties',unique)
    save(out/'checks.csv',checks)
    with (out/'manifest.sha256').open('w') as f:
        for p in sorted(out.glob('*.csv')):
            print(hashlib.sha256(p.read_bytes()).hexdigest(),' '+p.name,file=f)
    print('primary',h)
    print('manifest',hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]))
