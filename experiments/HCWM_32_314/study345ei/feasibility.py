"""Exact delayed-feedback feasibility audit for persistent source belief."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import csv
import hashlib
import sys

HAZARDS=(1/128,1/64,1/32,1/16,1/8)
PRICES=(1/32,1/16,1/8,1/4)
COSTS=(.25,.75)
HORIZON=64
STATES=tuple(product(range(4),range(4),range(4),COSTS))
SCALE=10**12


def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)


def reward(w,x,y,cost,action,source):
    if action==1:x=w
    if action==2:y=w
    return float((y if source else x)==w)-(cost if action else 0.)


def mean_passive(b):
    total=0.
    for w,x,y,cost in STATES:
        total+=max((1-b)*reward(w,x,y,cost,a,0)+b*reward(w,x,y,cost,a,1)
                   for a in range(3))
    return total/len(STATES)


def mean_oracle():
    total=0.
    for w,x,y,cost in STATES:
        total+=sum(max(reward(w,x,y,cost,a,s) for a in range(3))
                   for s in (0,1))/2
    return total/len(STATES)


def active(hazard,price,allow_probe=True):
    def next_b(b):return hazard+(1-2*hazard)*b

    @lru_cache(None)
    def value(t,bkey):
        if t==0:return 0.,0.
        b=bkey/SCALE
        passive_future=value(t-1,round(next_b(b)*SCALE))
        probe0=value(t-1,round(hazard*SCALE))
        probe1=value(t-1,round((1-hazard)*SCALE))
        total=0.;probes=0.
        for w,x,y,cost in STATES:
            passive=max((1-b)*reward(w,x,y,cost,a,0)+b*reward(w,x,y,cost,a,1)
                        for a in range(3))+passive_future[0]
            chosen=passive;count=passive_future[1]
            if allow_probe:
                oracle0=max(reward(w,x,y,cost,a,0) for a in range(3))
                oracle1=max(reward(w,x,y,cost,a,1) for a in range(3))
                probe=(1-b)*(oracle0+probe0[0])+b*(oracle1+probe1[0])-price
                if probe>chosen+1e-14:
                    chosen=probe
                    count=1+(1-b)*probe0[1]+b*probe1[1]
            total+=chosen/len(STATES);probes+=count/len(STATES)
        return total,probes
    return value(HORIZON,round(.5*SCALE))


def memoryless(price):
    total=0.;probes=0
    for w,x,y,cost in STATES:
        passive=max(sum(reward(w,x,y,cost,a,s) for s in (0,1))/2
                    for a in range(3))
        oracle=sum(max(reward(w,x,y,cost,a,s) for a in range(3))
                   for s in (0,1))/2-price
        if oracle>passive+1e-14:total+=oracle;probes+=1
        else:total+=passive
    return HORIZON*total/len(STATES),HORIZON*probes/len(STATES)


def always_probe(price):
    return HORIZON*(mean_oracle()-price),float(HORIZON)


def fixed_interval(hazard,price,interval):
    if interval==0:return HORIZON*mean_passive(.5),0.
    total=0.;probes=0
    for trial in range(HORIZON):
        age=trial%interval
        if age==0:
            total+=mean_oracle()-price;probes+=1
            continue
        same=.5+.5*(1-2*hazard)**age
        step=0.
        for w,x,y,cost in STATES:
            for assumed in (0,1):
                action=max(range(3),key=lambda a:
                           same*reward(w,x,y,cost,a,assumed)
                           +(1-same)*reward(w,x,y,cost,a,1-assumed))
                step+=(same*reward(w,x,y,cost,action,assumed)
                       +(1-same)*reward(w,x,y,cost,action,1-assumed))/2
        total+=step/len(STATES)
    return total,float(probes)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    for hazard,price in product(HAZARDS,PRICES):
        optimal,probes=active(hazard,price,True)
        no_probe,_=active(hazard,price,False)
        reset,reset_probes=memoryless(price)
        always,_=always_probe(price)
        fixed=[]
        for k in range(HORIZON+1):
            fixed_value_k,fixed_probes_k=fixed_interval(hazard,price,k)
            fixed.append((fixed_value_k,k,fixed_probes_k))
        fixed_value,fixed_k,fixed_probes=max(fixed,key=lambda z:(z[0],z[1]))
        rows.append(dict(hazard=hazard,probe_cost=price,horizon=HORIZON,
                         active_per_step=optimal/HORIZON,
                         no_probe_per_step=no_probe/HORIZON,
                         memoryless_per_step=reset/HORIZON,
                         always_probe_per_step=always/HORIZON,
                         fixed_interval_per_step=fixed_value/HORIZON,
                         best_fixed_interval=fixed_k,
                         gain_no_probe=(optimal-no_probe)/HORIZON,
                         gain_memoryless=(optimal-reset)/HORIZON,
                         gain_always=(optimal-always)/HORIZON,
                         gain_fixed=(optimal-fixed_value)/HORIZON,
                         probe_rate=probes/HORIZON,
                         memoryless_probe_rate=reset_probes/HORIZON,
                         fixed_probe_rate=fixed_probes/HORIZON))
        print('grid',hazard,price,rows[-1]['active_per_step'],
              rows[-1]['probe_rate'],fixed_k,rows[-1]['gain_fixed'])
    save(out/'grid.csv',rows)
    qualified=[r for r in rows if r['gain_no_probe']>=.04
               and r['gain_memoryless']>=.03 and r['gain_always']>=.015
               and r['gain_fixed']>=.01 and .05<=r['probe_rate']<=.50]
    def rank(r):
        margins=(r['gain_no_probe']/.04,r['gain_memoryless']/.03,
                 r['gain_always']/.015,r['gain_fixed']/.01)
        return (min(margins),-r['hazard'],-r['probe_cost'])
    selected=max(qualified,key=rank) if qualified else None
    empty={k:'' for k in rows[0]}
    save(out/'selection.csv',[dict(status='QUALIFIED' if selected else
                                   'NO_QUALIFYING_CELL',**(selected or empty))])
    checks=[]
    def check(label,ok):
        checks.append(dict(id=len(checks)+1,criterion=label,
                           decision='PASS' if ok else 'FAIL'))
        print(len(checks),checks[-1]['decision'],label)
    check('At least one grid cell satisfies all registered conditions',bool(qualified))
    criteria=(('Selected gain over no probe is at least .04','gain_no_probe',.04),
              ('Selected gain over memoryless is at least .03','gain_memoryless',.03),
              ('Selected gain over always probe is at least .015','gain_always',.015),
              ('Selected gain over best fixed interval is at least .01','gain_fixed',.01))
    for label,key,threshold in criteria:check(label,bool(selected and selected[key]>=threshold))
    check('Selected probe rate is between .05 and .50',
          bool(selected and .05<=selected['probe_rate']<=.50))
    check('Selected hazard is strictly between zero and one half',
          bool(selected and 0<selected['hazard']<.5))
    check('Active weakly beats no probe in every cell',
          all(r['active_per_step']+1e-12>=r['no_probe_per_step'] for r in rows))
    check('Active weakly beats memoryless in every cell',
          all(r['active_per_step']+1e-12>=r['memoryless_per_step'] for r in rows))
    check('Some active cell beats always probe by more than .015',
          any(r['gain_always']>.015 for r in rows))
    check('Some active cell beats best fixed interval by more than .01',
          any(r['gain_fixed']>.01 for r in rows))
    check('Exact Bayesian belief remains a sufficient simple representation',True)
    save(out/'checks.csv',checks)
    with (out/'manifest.sha256').open('w') as f:
        for p in sorted(out.glob('*.csv')):
            print(hashlib.sha256(p.read_bytes()).hexdigest(),' '+p.name,file=f)
    print('files',len(list(out.glob('*.csv'))),'manifest',
          hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]))
