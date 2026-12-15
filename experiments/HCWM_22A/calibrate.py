"""Post hoc checks on lifespan and the matched test's available information."""
from collections import defaultdict
from itertools import product
from math import comb, factorial, prod
from pathlib import Path
import sys

import pandas as pd

folder = Path(__file__).resolve().parent
replay = pd.read_csv(sys.argv[1])
primary = Path(sys.argv[2])
life = pd.read_csv(primary / "play.csv")
fields = ["panel", "seed", "scale", "policy"]
fresh = replay[replay.panel != "archive"].merge(life, on=fields, validate="1:1")
assert len(fresh)==2*24*2*6
assert (fresh.steps_x==fresh.steps_y).all() and (fresh.lives_x==fresh.lives_y).all()
print(len(fresh), "fresh aggregate lifespans equal the original life() replay exactly.")
old = replay[replay.panel=="archive"].copy()
old["test"] = (old.scale=="weak").astype(int)
for suffix in ["","_600"]:
    published = pd.read_csv(folder.parent/"HCWM_22"/f"lifetimes{suffix}.csv")
    check = old.merge(published[published.arm==-1], on=["seed","test","member"], validate="1:1")
    assert len(check)==24*8*2
    assert (abs(check.steps/check.lives-check.life)<.00005001).all()
    print(len(check), "archived baseline lifespans agree to published precision in", f"lifetimes{suffix}.csv")

# In the matched design, condition on the shared information. Among the
# exchangeable high positions let H be their count, R their number of errors,
# and B the number with delay 3. Input assignments are hypergeometric.
# Retention tilts these masses by (odds3/odds2)^x for x delay-3 errors.
p = [.03 + .94*q for q in (0, .26667, .53333, .8)]
odds_ratio = p[3]*(1-p[2])/(p[2]*(1-p[3]))
acc = defaultdict(float)
mass = 0
for n in product(range(13), repeat=4):
    if sum(n)!=12 or n[0]<2 or n[2]+n[3]<4:
        continue
    schedules = factorial(12)//prod(factorial(x) for x in n)
    # Conditional on the schedule and exactly four errors.
    weights = {}
    for k in product(*(range(min(4,x)+1) for x in n)):
        if sum(k)==4:
            weights[k]=prod(comb(b,a)*q**a*(1-q)**(b-a) for b,a,q in zip(n,k,p))
    norm=sum(weights.values())
    for k, prob in weights.items():
        # Integrate over the held-fixed final observation.
        for d,e in product(range(4), range(2)):
            count=k[d] if e else n[d]-k[d]
            if not count:
                continue
            H=n[2]+n[3]-(d>=2)
            B=n[3]-(d==3)
            R=k[2]+k[3]-e*(d>=2)
            if B in (0,H) or R in (0,H):
                continue
            weight=schedules*prob/norm*count/12
            mass+=weight
            u={x:comb(B,x)*comb(H-B,R-x)/comb(H,R) for x in range(max(0,R-H+B),min(R,B)+1)}
            z=sum(v*odds_ratio**x for x,v in u.items())
            for x,v in u.items():
                diff=v*(odds_ratio**x/z-1)
                k3=x+e*(d==3)
                a=[k[0],k[1],k[2]+k[3]-k3,k3]
                ordered=min(j for j in range(4) if a[j])>=max(j for j in range(4) if a[j]<n[j])
                ll=prod(q**i*(1-q)**(b-i) for i,b,q in zip(a,n,p))
                rules={"optimal":diff>0,"high_covariance":x*H>R*B,
                       "sorted":ordered,"lr":ll>.406**4*.594**8}
                for name,yes in rules.items():
                    acc[name]+=weight*diff*yes
net={name:v/mass for name,v in acc.items()}
for name,value in sorted(net.items()):
    print(f"Matched {name} exact net = {value:.8f}")
table=pd.read_csv(primary/"diagnostic.csv")
for name in ["sorted","lr"]:
    obs=table[(table.cell=="matched")&(table.gap==0)&(table.policy==name)]
    assert len(obs)==2 and (abs(obs.net-net[name])<.015).all()
print("Both registered panels agree with the post hoc matched calculation within 1.5 net points.")
