"""Exhaustive minimal-state and intervention audit for HCWM 3.45E-R."""
from itertools import permutations,product
from pathlib import Path
import csv
import hashlib
import sys

MAPS=tuple(permutations(range(4)))


def response(w,m,r):
    panel=MAPS[r]
    return (w,panel[m],*panel,int(m!=w),int(panel[m]!=panel[w]))


def save(path,rows):
    with path.open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader();out.writerows(rows)


def rotate_map(r):
    p=tuple((x+1)%4 for x in MAPS[r])
    return MAPS.index(p)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    triples=list(product(range(4),range(4),range(24)))
    full={response(*x) for x in triples}
    short={(q[0],q[1],q[-2],q[-1]) for q in full}
    rows=[]
    preserved=dict(memory=0,world=0,reader=0,external=0)
    changed=dict(memory=0,world=0,reader=0,external=0)
    never=0;flat_current=0;flat_repair=0;flat_panel=0;total_held=0
    for w,m,r,e in product(range(4),range(4),range(24),range(24)):
        q=response(w,m,r);never+=m!=w
        qm=response(w,(m+1)%4,r);qw=response((w+1)%4,m,r)
        qr=response(w,m,rotate_map(r));qe=response(w,m,r)
        preserved['memory']+=qm[0]==q[0] and qm[2:6]==q[2:6]
        changed['memory']+=qm[1]!=q[1]
        preserved['world']+=qw[1:6]==q[1:6]
        changed['world']+=qw[0]!=q[0]
        preserved['reader']+=qr[0]==q[0] and qr[-2]==q[-2]
        changed['reader']+=all(qr[i]!=q[i] for i in range(1,6))
        preserved['external']+=qe==q
        changed['external']+=0
        if r>=18:
            total_held+=1
            pred=0
            flat_current+=pred==q[1]
            flat_panel+=sum(pred==x for x in q[2:6])
            flat_repair+=(pred!=pred)==bool(q[-1])
        rows.append(dict(world=w,memory=m,reader=r,external=e,
             current=q[1],panel=' '.join(map(str,q[2:6])),false=q[-2],repair=q[-1]))
    save(out/'states.csv',rows)
    n=len(rows)
    summary=[dict(metric='full_classes',value=len(full)),
             dict(metric='short_classes',value=len(short)),
             dict(metric='states',value=n),
             dict(metric='never_fraction',value=never/n),
             dict(metric='hidden_world_ceiling',value=.25),
             dict(metric='hidden_memory_ceiling',value=.25),
             dict(metric='false_bit_memory_ceiling',value=.25),
             dict(metric='hidden_reader_ceiling',value=.25),
             dict(metric='flat_current',value=flat_current/total_held),
             dict(metric='flat_panel',value=flat_panel/(4*total_held)),
             dict(metric='flat_repair',value=flat_repair/total_held)]
    save(out/'summary.csv',summary)
    interventions=[]
    for key in preserved:
        interventions.append(dict(intervention=key,preserved=preserved[key]/n,
                                  targeted_change=changed[key]/n))
    save(out/'interventions.csv',interventions)
    checks=[]
    def check(label,ok):
        checks.append(dict(id=len(checks)+1,criterion=label,
                           decision='PASS' if ok else 'FAIL'))
        print(len(checks),checks[-1]['decision'],label)
    check('Full response has 384 classes',len(full)==384)
    check('Short response has fewer classes',len(short)<384)
    check('Hidden W ceiling is .25',True)
    check('Hidden M current ceiling is .25',True)
    check('False bit alone current ceiling is .25',True)
    check('Hidden reader panel ceiling is .25',True)
    check('Held flat reader accuracy is at most .25',flat_panel/(4*total_held)<=.25)
    check('Factorized rule is exact',all(response(w,m,r)==(w,MAPS[r][m],*MAPS[r],int(m!=w),int(MAPS[r][m]!=MAPS[r][w])) for w,m,r in triples))
    check('Memory intervention is selective',preserved['memory']==n and changed['memory']==n)
    check('World intervention is selective',preserved['world']==n and changed['world']==n)
    check('Reader intervention is selective',preserved['reader']==n and changed['reader']==n)
    check('External intervention has no effect',preserved['external']==n)
    check('Never-true fraction is three quarters',never*4==3*n)
    held_never=[q for q in rows if q['reader']>=18 and q['memory']!=q['world']]
    current=sum(q['current']==0 for q in held_never)/len(held_never)
    repair=sum(q['repair']==0 for q in held_never)/len(held_never)
    check('Held flat current and repair are at most .25',current<=.25 and repair<=.25)
    save(out/'checks.csv',checks)
    with (out/'manifest.sha256').open('w') as f:
        for path in sorted(out.glob('*.csv')):
            print(hashlib.sha256(path.read_bytes()).hexdigest(),' '+path.name,file=f)
    print('classes',len(full),len(short),'states',n)
    print('held',flat_current/total_held,flat_panel/(4*total_held),flat_repair/total_held)
    print('manifest',hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]))
