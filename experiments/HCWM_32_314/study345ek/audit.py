"""Finite assignment and intervention audit. Exhaustive, no Monte Carlo."""
import csv
import hashlib
import sys
from pathlib import Path
from itertools import combinations,permutations
from math import comb
import numpy as np


def save(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    maps=np.array(list(permutations(range(4))))
    code=np.array([[1,1,1,1],[1,-1,1,-1],[1,1,-1,-1],[1,-1,-1,1]],float)/2
    weights=np.stack([np.linalg.lstsq(code,np.eye(4)[p],rcond=None)[0] for p in maps])
    reader=(code@weights).argmax(2)
    save(out/'weights.csv',[dict(reader=i,outputs=' '.join(map(str,p)),
         weights=' '.join(map(str,weights[i].ravel()))) for i,p in enumerate(maps)])
    i,e,w,m=np.indices((24,24,4,4)).reshape(4,-1)
    truth=reader[i,m]
    stats=[];samples=[]
    for k in range(5):
        sets=list(combinations(range(4),k))
        rows=[]
        for obs in sets:
            look=np.zeros_like(reader)
            look[:,list(obs)]=reader[:,list(obs)]
            observed=np.isin(np.arange(4),obs)
            def complete(examples):
                a=np.zeros_like(reader)
                for j,vals in enumerate(examples):
                    missing=sorted(set(range(4))-set(vals))
                    a[j,~observed]=missing[0] if missing else 0
                    a[j,observed]=vals
                return a
            own=complete(reader[:,list(obs)])
            shifted=complete((reader[:,list(obs)]+1)%4)
            forecast=own[i,m]
            def decisions(world,mem,own_table,other_table):
                # This candidate only consumes the designated internal bank.
                return world,own_table[i,mem]
            world,p=decisions(w,m,own,own[e])
            wm,pm=decisions(w,(m+1)%4,own,own[e])
            ww,pw=decisions((w+1)%4,m,own,own[e])
            wi,pi=decisions(w,m,shifted,own[e])
            we,pe=decisions(w,m,own,shifted[e])
            wz,pz=decisions(w,m*0,own,own[e])
            zw,zp=decisions(w*0,m,own,own[e])
            rows.append(dict(reader=i,novel=(~observed[m])&(w!=m),never=w!=m,
                joint=(world==w)&(p==truth),copy=m==truth,world=w==truth,
                static=truth==0,external=own[e,m]==truth,lookup=look[i,m]==truth,
                eliminate=forecast==truth,
                write=(pm==reader[i,(m+1)%4])&(wm==w)&(pm!=p),
                world_change=(ww==(w+1)%4)&(pw==p)&(ww!=world),
                own_change=(pi==(truth+1)%4)&(wi==w)&(pi!=p),
                external_change=(pe==p)&(we==world),
                erase_mem=pz==truth,spare_world=wz==w,erase_world=zw==w,spare_mem=zp==truth))
        d={name:np.concatenate([r[name] for r in rows]) for name in rows[0]}
        for label,mask in [('all',np.ones_like(d['novel'])),('never',d['never']),('novel',d['novel'])]:
            if not mask.any():continue
            def record(mask):
                return dict(k=k,panel=label,n=int(mask.sum()),
                    **{name:float(a[mask].mean()) for name,a in d.items()
                       if name not in ('reader','novel','never')})
            stats.append(record(mask))
            for j in range(24):
                samples.append(dict(reader=j,**record(mask&(d['reader']==j))))
    save(out/'panels.csv',stats)
    save(out/'by_reader.csv',samples)
    def panel(k,s):return next(x for x in stats if x['k']==k and x['panel']==s)
    a=panel(3,'all');b=panel(3,'novel')
    checks=[]
    def check(name,ok):
        checks.append(dict(id=len(checks)+1,criterion=name,decision='PASS' if ok else 'FAIL'))
        print(len(checks),checks[-1]['decision'],name)
    check('Fitted reader fidelity',np.array_equal(reader,maps))
    check('State counts',all(panel(k,'all')['n']==24**2*16*comb(4,k) for k in range(5)))
    check('Unseen oracle attained',all(abs(panel(k,'novel')['eliminate']-1/(4-k))<1e-12 for k in range(4)))
    check('Memory hidden bound',a['erase_mem']<=.25)
    check('Wrong bank and static controls',max(b[x] for x in ('world','copy','static','external'))<=.25)
    check('Direct lookup ceiling',b['lookup']<=.25)
    check('Completion gain',b['eliminate']-b['lookup']>=.50)
    check('Joint accuracy',a['joint']>=.99)
    check('Selective writes',min(a['write'],a['world_change'])>=.99)
    check('Reader interventions',min(a['own_change'],a['external_change'])>=.99)
    check('Selective erasures',min(a['spare_mem'],a['spare_world'])>=.99 and
          max(a['erase_mem'],a['erase_world'])<=.25)
    check('Two examples leave ambiguity',1/(4-2)<=.5 and panel(2,'novel')['eliminate']<=.5)
    save(out/'checks.csv',checks)
    with (out/'manifest.sha256').open('w') as f:
        for p in sorted(out.glob('*.csv')):
            print(hashlib.sha256(p.read_bytes()).hexdigest(),' '+p.name,file=f)
    print('states',sum(d['n'] for d in stats if d['panel']=='all'))
    print('manifest',hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]))
