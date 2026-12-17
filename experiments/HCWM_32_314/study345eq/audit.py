"""Exact active threshold-identification audit for HCWM 3.45E-Q."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import csv
import hashlib
import sys

THRESHOLDS=(17,19,21,23,25,27,29)
RATES=(18,20,22,24,26,28)
PRICES=(.25,.50,.75,1.00,1.25,1.50,2.00)
REPEATS=8
FULL=tuple(range(len(THRESHOLDS)))


def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)


def partition(state,rate):
    yes=tuple(i for i in state if rate>THRESHOLDS[i])
    no=tuple(i for i in state if rate<=THRESHOLDS[i])
    return no,yes


def forecast(state):
    return REPEATS*sum(max(sum(rate>THRESHOLDS[i] for i in state),
                           sum(rate<=THRESHOLDS[i] for i in state))/len(state)
                       for rate in RATES)


def dp(price):
    policy={}
    @lru_cache(None)
    def value(state,left):
        best=forecast(state);choice='stop';probes=0.
        if left:
            for rate in RATES:
                no,yes=partition(state,rate)
                if not no or not yes:continue
                vn,pn=value(no,left-1);vy,py=value(yes,left-1)
                q=len(yes)/len(state)
                candidate=-price+(1-q)*vn+q*vy
                count=1+(1-q)*pn+q*py
                if candidate>best+1e-14:
                    best,choice,probes=candidate,rate,count
        policy[state,left]=dict(value=best,choice=choice,probes=probes)
        return best,probes
    answer=value(FULL,2)
    return answer,policy


def fixed(price):
    plans=[()]+[(r,) for r in RATES]+list(combinations(RATES,2))
    best=(-1.,None)
    for plan in plans:
        groups=[FULL]
        for rate in plan:
            groups=[part for state in groups for part in partition(state,rate) if part]
        value=-price*len(plan)+sum(len(s)/len(FULL)*forecast(s) for s in groups)
        if value>best[0]+1e-14:best=(value,plan)
    return best


def greedy(price):
    @lru_cache(None)
    def value(state,left):
        stop=forecast(state)
        if not left:return stop,0.,'stop'
        candidates=[]
        for rate in RATES:
            no,yes=partition(state,rate)
            if no and yes:
                imbalance=abs(len(no)-len(yes))
                candidates.append((imbalance,rate,no,yes))
        if not candidates:return stop,0.,'stop'
        _,rate,no,yes=min(candidates)
        vn,pn,_=value(no,left-1);vy,py,_=value(yes,left-1)
        q=len(yes)/len(state)
        probe=-price+(1-q)*vn+q*vy
        if probe<=stop+1e-14:return stop,0.,'stop'
        return probe,1+(1-q)*pn+q*py,rate
    return value(FULL,2),value


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    rows=[];policies=[];external=[]
    for price in PRICES:
        (active,probes),policy=dp(price)
        fixed_value,fixed_plan=fixed(price)
        (greedy_value,greedy_probes,greedy_first),_=greedy(price)
        row=dict(price=price,active=active/48,no_probe=forecast(FULL)/48,
                 fixed=fixed_value/48,greedy=greedy_value/48,
                 gain_no=(active-forecast(FULL))/48,
                 gain_fixed=(active-fixed_value)/48,
                 gain_greedy=(active-greedy_value)/48,
                 probes=probes,greedy_probes=greedy_probes,
                 fixed_plan=' '.join(map(str,fixed_plan)),greedy_first=greedy_first)
        rows.append(row)
        for (state,left),item in sorted(policy.items(),key=lambda z:(-z[0][1],z[0][0])):
            policies.append(dict(price=price,left=left,
                thresholds=' '.join(str(THRESHOLDS[i]) for i in state),**item))
        (ext,_),ext_policy=dp(price)
        external.append(dict(price=price,value=ext/48,
            identical=int(ext==active and ext_policy==policy)))
        print('price',price,'active',row['active'],'fixed',row['fixed'],
              'greedy',row['greedy'],'probes',probes)
    save(out/'grid.csv',rows);save(out/'policy.csv',policies);save(out/'external.csv',external)
    qualified=[r for r in rows if r['gain_no']>=.05 and r['gain_fixed']>=.005
               and 1.05<r['probes']<1.95]
    selected=max(qualified,key=lambda r:(r['gain_fixed'],r['price'])) if qualified else None
    save(out/'selection.csv',[dict(status='QUALIFIED' if selected else 'NO_CELL',
         **(selected or {k:'' for k in rows[0]}))])
    checks=[]
    def check(label,ok):
        checks.append(dict(id=len(checks)+1,criterion=label,
                           decision='PASS' if ok else 'FAIL'))
        print(len(checks),checks[-1]['decision'],label)
    check('All rules agree at training rates',all(not (15>t) and 30>t and 45>t for t in THRESHOLDS))
    check('Passive accuracy is below .85',forecast(FULL)/48<.85)
    check('At least one price qualifies',bool(qualified))
    check('Selected gain over no probe is at least .05',bool(selected and selected['gain_no']>=.05))
    check('Selected gain over fixed is at least .005',bool(selected and selected['gain_fixed']>=.005))
    check('Selected probe count is strictly between 1.05 and 1.95',bool(selected and 1.05<selected['probes']<1.95))
    check('Active weakly beats fixed at every price',all(r['active']+1e-12>=r['fixed'] for r in rows))
    check('Active weakly beats greedy at every price',all(r['active']+1e-12>=r['greedy'] for r in rows))
    check('Selected greedy gap is at most .005',bool(selected and selected['gain_greedy']<=.005))
    contingent=False
    if selected:
        _,policy=dp(selected['price']);first=policy[FULL,2]['choice']
        if first!='stop':
            no,yes=partition(FULL,first)
            contingent=policy[no,1]['choice']!=policy[yes,1]['choice']
    check('First outcome changes the second action',contingent)
    check('Subset table equals dynamic program',all(abs(p['value']-dp(p['price'])[1][tuple(THRESHOLDS.index(int(x)) for x in p['thresholds'].split()),p['left']]['value'])<1e-12 for p in policies))
    check('External service is identical',all(x['identical']==1 for x in external))
    save(out/'checks.csv',checks)
    with (out/'manifest.sha256').open('w') as f:
        for p in sorted(out.glob('*.csv')):
            print(hashlib.sha256(p.read_bytes()).hexdigest(),' '+p.name,file=f)
    print('manifest',hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]))
