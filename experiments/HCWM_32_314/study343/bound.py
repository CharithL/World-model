"""Exact finite one-bit bound. Python standard library only. No learning."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import csv
import hashlib
import sys

LOW, HIGH, PRICE = F(2,100), F(38,100), F(25,1000)
OFFERS = [(i,c) for i in (0,1) for c in (F(9,100),F(29,100))]
STAGE = ('memory','relay')


def success(fault, protected):
    a,b = [HIGH if fault == j and protected != j else LOW for j in (0,1)]
    return (1+((1-2*a)*(1-2*b))**3)/2


def distribution(port, side):
    if port == 'skip':
        return [(F(1,2),F(1,2))]
    mass = []
    for k in range(9):
        row = []
        for fault in (0,1):
            m,e = ((HIGH,LOW) if fault==0 else (LOW,HIGH))
            p = (m,e)[side] if port == 'selective' else m+e-2*m*e
            row.append(comb(8,k)*p**k*(1-p)**(8-k)/2)
        mass.append(tuple(row))
    assert tuple(map(sum,zip(*mass))) == (F(1,2),F(1,2))
    if port == 'ordinary':
        assert all(x==y for x,y in mass)
    return mass


def values(port, side):
    # Each entry includes the 1/2 fault prior and probability of the record.
    return [tuple(tuple(sum(m[f]*(success(f,stage if a else -1)-a*cost)
                             for f in range(2)) for a in (0,1))
                  for stage,cost in OFFERS)
            for m in distribution(port, side)]


def signature(row):
    return tuple(int(b>a) for a,b in row)


def value(rows, code, price):
    total = F(0)
    for msg in sorted(set(code)):
        part = [r for r,x in zip(rows,code) if x == msg]
        total += sum(max(sum(r[j][a] for r in part) for a in (0,1))
                     for j in range(len(OFFERS)))
    return total/len(OFFERS) - price


def number(x):
    return format(float(x),'.15g')


def write(path,rows):
    with path.open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def solve(out):
    out.mkdir(exist_ok=False)
    bounds,details,policies,decisions = [],[],[],[]
    for side,stage in enumerate(STAGE):
        per_port = {}
        for port in ('skip','ordinary','selective'):
            pay = F(0) if port=='skip' else PRICE
            rows = values(port,side)
            sig = [signature(r) for r in rows]
            full = value(rows,list(range(len(rows))),pay)
            compact = value(rows,sig,pay)
            assert compact == full
            # With the offer known at encoding, store the best action for that offer.
            early = sum(r[j][sig[k][j]] for k,r in enumerate(rows)
                        for j in range(4))/4-pay
            assert early == full
            best = None
            for mask in range(1 << (len(rows)-1)):
                bits = (0,)+tuple((mask>>i)&1 for i in range(len(rows)-1))
                score = value(rows,bits,pay)
                if best is None or score > best:
                    best,win = score,bits
                if port=='selective':
                    policies.append(dict(side=stage,mask=mask,code='b'+''.join(map(str,bits)),
                                         net=number(score),exact=str(score)))
            per_port[port] = (full,best)
            bounds.append(dict(side=stage,port=port,full=number(full),one_bit=number(best),
                               early_bit=number(early),signatures=len(set(sig)),
                               best_code='b'+''.join(map(str,win)),full_exact=str(full),
                               bit_exact=str(best)))
            if port=='selective':
                assert len(set(sig))==3 and all(a!=b for row in rows for a,b in row)
                for k,(m,row) in enumerate(zip(distribution(port,side),rows)):
                    details.append(dict(side=stage,k=k,mass=number(sum(m)),
                         p_memory=number(m[0]/sum(m)),bit=win[k],
                         **{STAGE[s]+'_'+str(int(100*c)):sig[k][j]
                            for j,(s,c) in enumerate(OFFERS)}))
        full,bit = per_port['selective']
        skip = per_port['skip'][0]
        assert per_port['ordinary']==(skip-PRICE,skip-PRICE)
        best_bit = max(v[1] for v in per_port.values())
        gap = full-best_bit
        passed = full-skip > F(5,1000) and bit>skip and gap>F(25,10000)
        decisions.append(dict(side=stage,full=number(full),best_one_bit=number(best_bit),
                skip=number(skip),alias_optimum=number(skip),gap=number(gap),
                gap_exact=str(gap),half_gap=number(gap/2),passed=passed))
    assert {k:v for k,v in decisions[0].items() if k!='side'} == {
        k:v for k,v in decisions[1].items() if k!='side'}
    for file,rows in [('ports',bounds),('records',details),('partitions',policies),
                      ('gate',decisions)]:
        write(out/(file+'.csv'),rows)
    paths = sorted(out.glob('*.csv'))
    (out/'outputs.sha256').write_text(''.join(
        hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in paths))
    print(decisions)
    if not all(r['passed'] for r in decisions):
        raise SystemExit('Stop after the exact bound. Preserve all tables.')


if __name__=='__main__':
    solve(Path(sys.argv[1]))
