"""E-P: restore E-O networks and audit analytically known boundaries."""
import csv
import sys
import hashlib
from pathlib import Path
import numpy as np

SRC=Path(__file__).resolve().parent.parent/'study345eo'
sys.path.insert(0,str(SRC))
import transfer as eo

RATES=[i for i in range(10,51) if i not in (20,25)]


def read(file):
    with file.open() as f:
        return list(csv.DictReader(f))


def restore(s):
    d={}
    for row in read(SRC/'results'/f'parameters{s}.csv'):
        k=row['name'];dims=tuple(map(int,row['shape'].split()))
        d[k]=np.fromstring(row['values'],sep=' ',dtype=float if k in ['A','b','C','d'] else int).reshape(dims)
    return d


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    ref={(int(r['seed']),r['panel']):r for r in read(SRC/'results'/'scores.csv')}
    restored=True;trained=True;analytic=True;decomp=True;unchanged=True
    rows=[];cross=[];error23=[]
    for s in eo.SEEDS:
        net=restore(s)
        ip,it,t,ib=np.indices((6,24,4,4)).reshape(4,-1)
        m,w,u=eo.TRIP[it].T
        p=net['permutations'][ip];b=net['profiles'][ib]
        c=eo.P[p,m];d=eo.P[p,u];a=eo.B[b,m];bb=eo.B[b,u]
        f20=(t!=c)&(t!=d)&(a==2)
        f25=(t==d)&(a==2)&(bb==2)
        j=np.arange(len(m));choices=[]
        for rate in RATES:
            rr=np.full(len(m),rate)
            pre,post=eo.generate(p,b,u,t,rr)
            truth=post[j,m]
            expected=np.where((t!=c)&(rate*np.where(t==d,10-bb,10)>100*a),t,c)
            analytic&=np.array_equal(expected,truth)
            q=eo.predict(net,eo.signals(pre,m,u,t,rr))
            tab=np.where(net['table'][eo.keys(pre,m,u,t,rr)],t,c)
            change=truth!=c
            choices.append(q==t)
            wrong=q!=truth
            late=change&(q==c)
            early=(~change)&(q==t)&(t!=c)
            other=wrong&~(late|early)
            decomp&=bool(np.array_equal(wrong,late|early|other) and not np.any(late&early))
            row=dict(seed=s,rate=rate,n=len(q),changed=int(change.sum()),wrong=int(wrong.sum()),
                     late=int(late.sum()),early=int(early.sum()),other=int(other.sum()),
                     at20=int((wrong&f20).sum()),at25=int((wrong&f25).sum()),
                     table_wrong=int((tab!=truth).sum()))
            rows.append(row)
            if rate in (23,40):
                orig=ref[s,'rate'+str(rate)]
                for key,value in [('accuracy',(~wrong).mean()),('changed',(~wrong[change]).mean()),
                                  ('stable',(~wrong[~change]).mean()),('table',(tab==truth).mean())]:
                    restored&=bool(abs(value-float(orig[key]))<=1e-12)
            if rate in eo.RATES:trained&=not wrong.any()
            if rate==23:error23.append(row)
        for boundary,mask in [(20,f20),(25,f25)]:
            x=np.array(choices)[:,mask]
            seen=x.any(0)
            reverse=(x[:-1]&~x[1:]).any(0)
            first=np.array(RATES)[x[:,seen].argmax(0)]
            shift=(first-boundary-1)/100
            cross.append(dict(seed=s,boundary=boundary,n=len(seen),missing=int((~seen).sum()),
                              reversal=int(reverse.sum()),monotone=int((seen&~reverse&~x[0]).sum()),
                              mean_first=first.mean()/100,shift=shift.mean(),
                              earliest=first.min()/100,latest=first.max()/100))
        unchanged&=all(np.array_equal(v,net[k]) for k,v in restore(s).items())
        print(s,'errors at .23',error23[-1]['wrong'],'late',error23[-1]['late'])
    eo.save(out/'by_seed.csv',rows);eo.save(out/'crossings.csv',cross)
    eo.save(out/'errors23.csv',error23)
    pooled=[]
    for rate in RATES:
        group=[r for r in rows if r['rate']==rate]
        pooled.append(dict(rate=rate,**{k:sum(v[k] for v in group) for k in group[0] if k not in ('seed','rate')}))
    eo.save(out/'rates.csv',pooled)
    r=next(d for d in pooled if d['rate']==23)
    monotone=sum(d['monotone'] for d in cross)/sum(d['n'] for d in cross)
    late_seeds=sum(d['shift']>=.01-1e-12 for d in cross if d['boundary']==20)
    early_seeds=sum(d['shift']<=-.01+1e-12 for d in cross if d['boundary']==25)
    tests=[('archive',restored),('training rates',trained),('analytic',analytic),
           ('decomposition',decomp),('late errors',r['wrong']>0 and r['late']>=.9*r['wrong']),
           ('point20 errors',r['wrong']>0 and r['at20']>=.9*r['wrong']),
           ('monotonicity',monotone>=.95),('late seeds',late_seeds>=12),
           ('early seeds',early_seeds>=12),('immutable parameters',unchanged)]
    decisions=[]
    for k,(name,ok) in enumerate(tests,1):
        decisions.append(dict(id=k,criterion=name,decision='PASS' if ok else 'FAIL'))
        print(k,name,decisions[-1]['decision'])
    print('monotone',monotone,'late seeds',late_seeds,'early seeds',early_seeds)
    print('pooled',r)
    eo.save(out/'checks.csv',decisions)
    with (out/'manifest.sha256').open('w') as f:
        for path in sorted(out.glob('*.csv')):
            print(hashlib.sha256(path.read_bytes()).hexdigest(),' '+path.name,file=f)
    print('manifest',hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]))
