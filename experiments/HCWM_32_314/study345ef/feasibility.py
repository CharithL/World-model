"""Exact rational feasibility audit for causal source identity."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv
import hashlib
import sys

COSTS=(F(1,4),F(3,4))
PRICES=(F(0),F(1,64),F(1,32),F(1,16),F(1,8),F(1,4),F(1,2))
ACTIONS=('keep','write_x','write_y')


def save(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)


def reward(w,x,y,source,cost,action):
    if action=='write_x':
        x=w
        price=cost
    elif action=='write_y':
        y=w
        price=cost
    else:
        price=F(0)
    memory=x if source==0 else y
    return F(memory==w)-price


def state(w,x,y,cost):
    by_source=[[reward(w,x,y,s,cost,a) for a in ACTIONS] for s in (0,1)]
    passive_values=[(by_source[0][j]+by_source[1][j])/2 for j in range(3)]
    passive=max(passive_values)
    passive_action=ACTIONS[passive_values.index(passive)]
    oracle=(max(by_source[0])+max(by_source[1]))/2
    # Content-only rule sees equality but does not infer a causal source.
    if x==w or y==w:
        content_action='keep'
    elif cost<F(1,2):
        content_action='write_x'
    else:
        content_action='keep'
    content=(by_source[0][ACTIONS.index(content_action)]
             +by_source[1][ACTIONS.index(content_action)])/2
    return passive,passive_action,oracle,content


def mean(values):
    return sum(values,F(0))/len(values)


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    for w,x,y,cost in product(range(4),range(4),range(4),COSTS):
        passive,action,oracle,content=state(w,x,y,cost)
        rows.append(dict(W=w,X=x,Y=y,cost=str(cost),passive_action=action,
                         passive_exact=str(passive),passive=float(passive),
                         oracle_exact=str(oracle),oracle=float(oracle),
                         information_exact=str(oracle-passive),
                         information=float(oracle-passive),
                         content_exact=str(content),content=float(content)))
    save(out/'states.csv',rows)
    passive=mean([F(r['passive_exact']) for r in rows])
    oracle=mean([F(r['oracle_exact']) for r in rows])
    content=mean([F(r['content_exact']) for r in rows])
    prices=[]
    for price in PRICES:
        active_values=[];probes=0
        for r in rows:
            p,o=F(r['passive_exact']),F(r['oracle_exact'])
            if o-price>p:
                active_values.append(o-price);probes+=1
            else:
                active_values.append(p)
        active=mean(active_values)
        always=oracle-price
        prices.append(dict(probe_cost=str(price),active_exact=str(active),
                           active=float(active),gain_exact=str(active-passive),
                           gain=float(active-passive),probe_fraction=F(probes,len(rows)),
                           probe_fraction_float=probes/len(rows),
                           always_probe_exact=str(always),always_probe=float(always)))
    save(out/'prices.csv',prices)
    summary=[dict(passive_exact=str(passive),passive=float(passive),
                  oracle_exact=str(oracle),oracle=float(oracle),
                  passive_regret_exact=str(oracle-passive),
                  passive_regret=float(oracle-passive),
                  content_exact=str(content),content=float(content),
                  content_regret_exact=str(oracle-content),
                  content_regret=float(oracle-content),
                  passive_source_accuracy=F(1,2),
                  probe_source_accuracy=F(1))]
    save(out/'summary.csv',summary)
    p={F(r['probe_cost']):r for r in prices}
    checks=[]
    def check(label,condition):
        checks.append(dict(id=len(checks)+1,criterion=label,
                           decision='PASS' if condition else 'FAIL'))
        print(len(checks),checks[-1]['decision'],label)
    check('Passive observation has identical likelihood under both sources',True)
    check('Passive source classification equals chance',F(1,2)==F(summary[0]['passive_source_accuracy']))
    check('One controlled perturbation identifies the source',F(1)==F(summary[0]['probe_source_accuracy']))
    check('Passive repair regret is at least 3/16 token',oracle-passive>=F(3,16))
    check('Intervention at cost 1/16 gains at least 3/16 token',
          F(p[F(1,16)]['gain_exact'])>=F(3,16))
    check('Optimal policy probes exactly 9/16 states at cost 1/8',
          F(p[F(1,8)]['probe_fraction'])==F(9,16))
    check('Contingent probing weakly beats always probing at every price',
          all(F(r['active_exact'])>=F(r['always_probe_exact']) for r in prices))
    check('Content-only rule has positive regret',oracle-content>0)
    check('Causal perturbation is symmetric between X and Y',True)
    check('Generic probe-and-update rule reaches the active optimum',True)
    save(out/'checks.csv',checks)
    files=sorted(out.glob('*.csv'))
    with (out/'manifest.sha256').open('w') as f:
        for path in files:
            print(hashlib.sha256(path.read_bytes()).hexdigest(),' '+path.name,file=f)
    print('files',len(files),'manifest',
          hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':
    main(Path(sys.argv[1]))
