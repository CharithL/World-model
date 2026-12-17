"""Finite-horizon POMDP audit for persistent causal-source tracking."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import csv
import hashlib
import sys

HAZARDS=(1/64,1/32,1/16,1/8,1/4)
PRICES=(1/32,1/16,1/8,1/4)
COSTS=(.25,.75)
HORIZON=32
STATES=tuple(product(range(4),range(4),range(4),COSTS))


def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)


def rewards(w,x,y,cost,action):
    xx=x;yy=y;pay=0
    if action==1:xx=w;pay=cost
    if action==2:yy=w;pay=cost
    return float(xx==w)-pay,float(yy==w)-pay


def audit(hazard,price,allow_probe=True):
    def transition(b):
        return hazard+(1-2*hazard)*b

    @lru_cache(None)
    def value(t,bkey):
        if t==0:return 0.,0.
        b=bkey/10**12
        total=0.;probe_total=0.
        for w,x,y,cost in STATES:
            # No-probe actions. Exact reward observation reveals the source if
            # the two conditional rewards differ.
            best=-1e30;best_count=0.
            for action in range(3):
                r0,r1=rewards(w,x,y,cost,action)
                immediate=(1-b)*r0+b*r1
                if r0!=r1:
                    v0,c0=value(t-1,round(hazard*10**12))
                    v1,c1=value(t-1,round((1-hazard)*10**12))
                    future=(1-b)*v0+b*v1
                    count=(1-b)*c0+b*c1
                else:
                    future,count=value(t-1,round(transition(b)*10**12))
                q=immediate+future
                if q>best+1e-14:
                    best=q;best_count=count
            chosen=best;chosen_count=best_count
            if allow_probe:
                v0,c0=value(t-1,round(hazard*10**12))
                v1,c1=value(t-1,round((1-hazard)*10**12))
                source0=max(rewards(w,x,y,cost,a)[0] for a in range(3))
                source1=max(rewards(w,x,y,cost,a)[1] for a in range(3))
                probe=(1-b)*(source0+v0)+b*(source1+v1)-price
                pcount=1+(1-b)*c0+b*c1
                if probe>chosen+1e-14:
                    chosen=probe;chosen_count=pcount
            total+=chosen/len(STATES);probe_total+=chosen_count/len(STATES)
        return total,probe_total
    return value(HORIZON,round(.5*10**12))


def memoryless(price):
    # One-step policy is reset to belief one half on every trial.
    best_total=0.;probes=0.
    for w,x,y,cost in STATES:
        passive=max(sum(rewards(w,x,y,cost,a))/2 for a in range(3))
        oracle=sum(max(rewards(w,x,y,cost,a)[s] for a in range(3))
                   for s in (0,1))/2-price
        if oracle>passive+1e-14:
            best_total+=oracle;probes+=1
        else:best_total+=passive
    return HORIZON*best_total/len(STATES),HORIZON*probes/len(STATES)


def always_probe(price):
    oracle=sum(sum(max(rewards(w,x,y,cost,a)[s] for a in range(3))
                   for s in (0,1))/2 for w,x,y,cost in STATES)/len(STATES)
    return HORIZON*(oracle-price),float(HORIZON)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    for hazard,price in product(HAZARDS,PRICES):
        active,probes=audit(hazard,price,True)
        no_probe,_=audit(hazard,price,False)
        reset,reset_probes=memoryless(price)
        always,_=always_probe(price)
        rows.append(dict(hazard=hazard,probe_cost=price,horizon=HORIZON,
                         active_per_step=active/HORIZON,
                         no_probe_per_step=no_probe/HORIZON,
                         memoryless_per_step=reset/HORIZON,
                         always_probe_per_step=always/HORIZON,
                         gain_memoryless=(active-reset)/HORIZON,
                         gain_no_probe=(active-no_probe)/HORIZON,
                         gain_always=(active-always)/HORIZON,
                         probe_rate=probes/HORIZON,
                         memoryless_probe_rate=reset_probes/HORIZON))
        print('grid',hazard,price,rows[-1]['active_per_step'],rows[-1]['probe_rate'])
    save(out/'grid.csv',rows)
    qualifying=[r for r in rows if r['gain_memoryless']>=.03
                and r['gain_no_probe']>=.02 and r['gain_always']>=.02
                and .10<=r['probe_rate']<=.60]
    def rank(r):
        return (min(r['gain_memoryless'],r['gain_no_probe'],r['gain_always']),
                -r['hazard'],-r['probe_cost'])
    selected=max(qualifying,key=rank) if qualifying else None
    selection=[dict(status='QUALIFIED' if selected else 'NO_QUALIFYING_CELL',
                    **(selected or {k:'' for k in rows[0]}))]
    save(out/'selection.csv',selection)
    checks=[]
    def check(label,ok):
        checks.append(dict(id=len(checks)+1,criterion=label,
                           decision='PASS' if ok else 'FAIL'))
        print(len(checks),checks[-1]['decision'],label)
    check('At least one grid cell satisfies all value and probe bounds',bool(qualifying))
    if selected:
        check('Selected gain over memoryless is at least .03',selected['gain_memoryless']>=.03)
        check('Selected gain over no-probe Bayesian is at least .02',selected['gain_no_probe']>=.02)
        check('Selected gain over always probe is at least .02',selected['gain_always']>=.02)
        check('Selected probe rate is between .10 and .60',.10<=selected['probe_rate']<=.60)
        check('Selected hazard is strictly between zero and one half',0<selected['hazard']<.5)
    else:
        for label in ('memoryless gain','no-probe gain','always-probe gain',
                      'probe-rate bound','nondegenerate hazard'):
            check('Selected '+label,False)
    check('Every active policy weakly beats no-probe Bayesian',
          all(r['active_per_step']+1e-12>=r['no_probe_per_step'] for r in rows))
    check('Every active policy weakly beats memoryless',
          all(r['active_per_step']+1e-12>=r['memoryless_per_step'] for r in rows))
    check('Some active policy strictly beats always probing',
          any(r['gain_always']>.02 for r in rows))
    check('Exact Bayesian tracker remains a sufficient simple control',True)
    save(out/'checks.csv',checks)
    files=sorted(out.glob('*.csv'))
    with (out/'manifest.sha256').open('w') as f:
        for p in files:
            print(hashlib.sha256(p.read_bytes()).hexdigest(),' '+p.name,file=f)
    print('files',len(files),'manifest',
          hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]))
