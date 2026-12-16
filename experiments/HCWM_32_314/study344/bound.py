"""Rational laws and an exhaustive three-message limit for HCWM 3.44."""
from fractions import Fraction as Q
from itertools import product
from math import comb, lcm
from pathlib import Path
import csv
import hashlib
import sys

N = 8
LO, HI = Q(1,10), Q(3,10)
FEE = Q(2,1000)
COSTS = (Q(18,1000), Q(40,1000), Q(62,1000))
OFFERS = tuple(product((0,1),COSTS))  # internal, external
MODES = ('cached','fresh','reversed','outsourced')
FAULTS = ('internal','external')


def rates(f):
    return (HI,LO) if f==0 else (LO,HI)


def law(mode,f):
    m,e = rates(f)
    q = m+e-2*m*e
    # For the outsourced replay the same arithmetic runs on a remote calculator.
    r = {'cached':m, 'fresh':q, 'reversed':e, 'outsourced':m}[mode]
    d = 2*r*(1-r)
    return [comb(N,k)*d**k*(1-d)**(N-k) for k in range(N+1)]


def terminal(f,repair=-1):
    m,e = rates(f)
    m = LO if repair==0 else m
    e = LO if repair==1 else e
    return 1-(m+e-2*m*e)/2  # third vote pivotal on half of goal triples


def rowlaw(mode):
    mass = [law(mode,f) for f in range(2)]
    assert all(sum(a)==1 for a in mass)
    return [[tuple(sum(mass[f][k]*(terminal(f,stage if buy else -1)-cost*buy)/2
                       for f in range(2)) for buy in range(2))
             for stage,cost in OFFERS] for k in range(N+1)]


def transcripts(f,mode):
    # Exhaust the ordered pair of reports under conflicting anchor votes.
    # The clean third vote has an independent uniform sign, hidden from the monitor.
    m,e = rates(f)
    ans = [Q(0)]*4
    for bit,a,b,c,d in product((0,1),repeat=5):
        p = Q(1,2)
        for value,rate in zip((a,b,c,d),(e,m,e,m)):
            p *= rate if value else 1-rate
        x = bit^a^b
        y = bit^(a if mode in ('cached','outsourced') else c)^(b if mode=='reversed' else d)
        ans[2*x+y] += p
    assert sum(ans)==1
    _,x,y,_ = ans
    assert x==y and (1-x-y)**N==law(mode,f)[0]
    return ans


def partitions(code=(0,)):
    # Restricted growth strings quotient out all permutations of message names.
    if len(code)==N+1:
        yield code
    else:
        for j in range(min(3,2+max(code))):
            yield from partitions(code+(j,))


def blocks(rows):
    # Cache optimal group values. Scale the exact rational inputs to integers.
    unit = lcm(*(v.denominator for row in rows for pair in row for v in pair))
    v = [[(int(a*unit),int(b*unit)) for a,b in row] for row in rows]
    best = {}
    for mask in range(1,1<<len(rows)):
        ids = [k for k in range(len(rows)) if mask & (1<<k)]
        payoff,action = 0,[]
        for j in range(len(OFFERS)):
            a,b = (sum(v[k][j][d] for k in ids) for d in (0,1))
            action.append(int(b>a))
            payoff += max(a,b)
        best[mask] = (payoff,tuple(action))
    return best,unit*len(OFFERS)


def evaluate(code,cache,den):
    ids = {s:sum(1<<k for k,i in enumerate(code) if i==s) for s in set(code)}
    score = Q(sum(cache[v][0] for v in ids.values()),den)-FEE
    return score,[cache[ids[x]][1] for x in code]


def dump(out,name,records):
    with (out/name).open('w',newline='') as file:
        w = csv.DictWriter(file,fieldnames=list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)


def fmt(x):
    return format(float(x),'.15g')


def signature(x):
    return 'a'+''.join(map(str,x))


def solve(out):
    out.mkdir(exist_ok=False)
    packets,conditions = [],[]
    for mode in MODES:
        for f in range(2):
            pair = transcripts(f,mode)
            packets.append(dict(mode=mode,fault=FAULTS[f],**{
                name:str(p) for name,p in zip(('00','01','10','11'),pair)}))
        a,b = [law(mode,f) for f in range(2)]
        cache,den = blocks(rowlaw(mode))
        full,acts = evaluate(range(N+1),cache,den)
        chance,_ = evaluate([0]*(N+1),cache,den)
        accuracy = sum(max(x,y) for x,y in zip(a,b))/2
        conditions.append(dict(mode=mode,optimal_net=fmt(full),diagnosis=fmt(accuracy),
                               no_evidence_net=fmt(chance),skip_net=fmt(chance+FEE)))
    dump(out,'pairs.csv',packets)
    dump(out,'conditions.csv',conditions)
    assert terminal(0)==terminal(1) and law('fresh',0)==law('fresh',1)
    assert transcripts(0,'fresh')==transcripts(1,'fresh')
    for f in range(2):
        assert law('reversed',1-f)==law('cached',f)==law('outsourced',f)
        assert transcripts(f,'cached')==transcripts(f,'outsourced')
    rows = rowlaw('cached')
    assert all(a!=b for row in rows for a,b in row)
    cache,den = blocks(rows)
    full,optimal = evaluate(range(N+1),cache,den)
    skip = evaluate([0]*(N+1),cache,den)[0]+FEE
    assert evaluate(range(N+1),*blocks(rowlaw('fresh')))[0]==skip-FEE
    # If the offer is known before storage, save its optimal binary action.
    early = sum(rows[k][j][optimal[k][j]] for k in range(N+1)
                for j in range(len(OFFERS)))/len(OFFERS)-FEE
    assert early==full
    choices,front = [],{}
    for code in partitions():
        val,act = evaluate(code,cache,den)
        n = max(code)+1
        choices.append(dict(states=n,encoding=signature(code),net=fmt(val)))
        if n not in front or val>front[n][0]:
            front[n] = (val,code,act)
    assert len(choices)==3281
    dump(out,'partitions.csv',choices)
    dump(out,'frontier.csv',[dict(states=m,net=fmt(v),exact=str(v),encoding=signature(c))
        for m,(v,c,_) in sorted(front.items())])
    best,code,tri = max(front.values(),key=lambda x:x[0])
    a,b = [law('cached',f) for f in range(2)]
    count = len(set(optimal))
    diagnosis = sum(max(x,y) for x,y in zip(a,b))/2
    assert evaluate(optimal,cache,den)[0]==full
    dump(out,'records.csv',[dict(k=k,given_internal=fmt(x),given_external=fmt(y),
         posterior_internal=fmt(x/(x+y)),optimal=signature(optimal[k]),message=code[k],
         best_three=signature(tri[k])) for k,(x,y) in enumerate(zip(a,b))])
    gap = full-max(skip,best)
    passed = count>=4 and diagnosis>Q(7,10) and best>skip and full-skip>Q(1,1000) and gap>Q(2,10000)
    gate = dict(full=fmt(full),three=fmt(best),skip=fmt(skip),early_bit=fmt(early),
                signatures=count,accuracy=fmt(diagnosis),gap=fmt(gap),gap_exact=str(gap),
                margin=fmt(gap/2),passed=passed)
    dump(out,'gate.csv',[gate])
    print(gate)
    (out/'outputs.sha256').write_text(''.join(
        hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n'
        for p in sorted(out.glob('*.csv'))))
    if not passed:
        raise SystemExit('Stop at exact feasibility. Retain the tables.')


if __name__=='__main__':
    solve(Path(sys.argv[1]))
