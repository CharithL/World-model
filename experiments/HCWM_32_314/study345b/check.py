"""Independent enumeration using the frozen 3.45A laws and rational probabilities."""
from fractions import Fraction as F
from math import comb, log
from pathlib import Path
import csv, sys
target=Path(sys.argv[1])
def binom(k,p):
    return comb(8,k)*p**k*(1-p)**(8-k)
R=range(9)
H=[binom(k,F(42,100)) for k in R]
L=[binom(k,F(18,100)) for k in R]
g=[(x+y)/2 for x,y in zip(H,L)]
m=[F(4,100)*(x-y)/(x+y) for x,y in zip(H,L)]
fresh=[binom(k,F(4488,10000)) for k in R]
assert sum(fresh)==sum(g)==1 and g!=fresh
with open('../study345a/results/distributions.csv') as f:
    data=list(csv.DictReader(f))
for k in R:
    assert g[k]==F(data[k]['mass_rational'])
    assert fresh[k]==F(data[9+k]['mass_rational'])
    assert abs(float(m[k]+F(87,100))-float(data[k]['repair_arithmetic']))<1e-14
pairs=list(csv.DictReader(open('../study345a/results/pairs.csv')))
def kl(x,y):
    return x*log(x/y)+(1-x)*log((1-x)/(1-y))
def info(d,r):
    return 1024*sum(float(g[k])*kl(.87+s*float(d[k]),.87+s*r*float(m[k])) for k in R for s in (-1,1))
with open(target/'exact.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['case','i','j','U','margin_i','margin_j','slope','fixed_nats','best_grid_nats','KL_decisions','mass_ok','action_ok'])
    for label,i,j in [('Cstar',0,4),('T1',1,3),('T2',2,3),('T3',0,5)]:
        d=m.copy()
        v=min(g[i],g[j])
        d[i]+=v*(m[j]-m[i])/g[i]
        d[j]+=v*(m[i]-m[j])/g[j]
        assert sum(g[k]*d[k] for k in R)==0
        assert [k for k in R if d[k]*m[k]<0]==[i,j]
        def service(u,a):
            prob=g[u]
            if u not in (i,j):return prob*(F(87,100)+a*m[u])
            h=j if u==i else i
            return (prob-v)*(F(87,100)+a*m[u])+v*(F(87,100)+a*m[h])
        assert all(service(k,a)==g[k]*(F(87,100)+a*d[k]) for k in R for a in (-1,1))
        assert service(i,1)!=g[i]*(F(87,100)+m[i])
        margins=[abs(x)-F(1,200) for x in d]
        assert min(margins)>0
        gain=[sum(g[k]*margins[k] for k in R if m[k]*d[k]*s<0) for s in (1,-1)]
        U=min(gain)*F(75,2)
        ref=next(x for x in pairs if int(x['i'])==i and int(x['j'])==j)
        assert gain[0]<gain[1] and abs(float(U)-float(ref['U_pts']))<1e-13
        best,r=min((info(d,h/20),h/20) for h in range(-20,21))
        assert 0<best<info(d,1)
        w.writerow([label,i,j,float(U),float(margins[i]),float(margins[j]),r,info(d,1),best,log(20)*8192/info(d,1),1,1])
gates=list(csv.DictReader(open('../study345a/results/gates.csv')))
assert [float(x['future_target']) for x in gates]==[.30460333032924813,.07042958527196891]
print('All four pair laws, direct versus routed success masses, mismatch, preserved marginals, B/E and frozen targets verified.')

