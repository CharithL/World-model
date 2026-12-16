"""Rational checks, KL rates and the only input to the online kernel."""
import csv
import math
import sys
from pathlib import Path
from fractions import Fraction as F

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
N = range(9)
half, one, zero = F(1,2), F(1), F(0)
base, sure, gap = F(87,100), F(875,1000), F(8,100)
def pmf(x):
    return [math.comb(8,k)*x**k*(1-x)**(8-k) for k in N]
H,L,B = map(pmf, (F(42,100),F(18,100),F(4488,10000)))
G = [(a+b)/2 for a,b in zip(H,L)]
p = [a/(a+b) for a,b in zip(H,L)]
def write(file, header, rows):
    with (out/file).open('w',newline='') as stream:
        w = csv.writer(stream,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def change(i,j):
    # Move equal total mass, separately tracking the two joint fault masses.
    new = []
    for law in (H,L):
        t = law.copy()
        d = min(G[i],G[j])*(law[i]/G[i]-law[j]/G[j])
        t[i] -= d
        t[j] += d
        assert min(t)>=0 and sum(t)==1
        new.append(t)
    assert all((a+b)/2 == g for a,b,g in zip(*new,G))
    return [a/(a+b) for a,b in zip(*new)]
def odds(v):
    return [(x-half)*gap for x in v]
def value(v,mode):
    # excess above abstention on free choices, point units over all trials
    return 75*sum(g*max(zero,base+(abs(d) if mode==0 else mode*(1 if a>half else -1)*d)-sure)
                  for g,d,a in zip(G,odds(v),p))

rows = []
eligible = []
for i in N:
    for j in range(i+1,9):
        v=change(i,j)
        flip=[k for k in N if (v[k]-half)*(p[k]-half)<0]
        h,keep,invert=[value(v,m) for m in (0,1,-1)]
        U=(h-max(keep,invert))/2
        ok=len(flip)==2 and all(base+abs(odds(v)[k])>F(885,1000) for k in flip)
        if ok: eligible.append((i,j))
        rows.append((i,j,' '.join(map(str,flip)),float(v[i]),float(v[j]),float(keep),
                     float(invert),float(U),ok))
assert eligible==[(0,4)]
write('pairs.csv','i j changed p_i p_j keep_pts reverse_pts U_pts eligible',rows)

v=change(0,4)
r=[one-a for a in p]
weak=[(x+half)/2 for x in p]
flat=[half]*9
laws=[p,flat,r,weak,flat,v]
names=['ordinary','fresh','reverse','weak','random','partial']
assert sum(G)==sum(B)==1 and all(g>0 for g in G+B)
assert [k for k in N if (v[k]-half)*(p[k]-half)<0]==[0,4]
assert base+abs(odds(v)[4]) < F(895,1000)
assert value(v,1)>value(v,-1)
assert value(r,1)==0 and value(r,-1)==value(r,0)==value(p,0)
assert all(base+abs(d)>sure for d in odds(p))
assert value(flat,0)==0
assert all(G[k]*2==H[k]+L[k] and r[k]==L[k]/(2*G[k]) for k in N)
def joint(law,counts):
    return [g*(base+a*d if y else 1-base-a*d)/2
            for g,d in zip(counts,odds(law)) for a in [-1,1] for y in [0,1]]
original,reverse=joint(p,G),joint(r,G)
for w,law in [(half,flat),(F(3,4),weak)]:
    assert joint(law,G)==[w*a+(1-w)*b for a,b in zip(original,reverse)]
# In the two resampled stages the net third-vote flip is .34 under either location.
for alpha,beta in [(F(3,10),F(1,10)),(F(1,10),F(3,10))]:
    net=alpha+beta-2*alpha*beta
    assert pmf(2*net*(1-net))==B
assert [(a+b)/2 for a,b in zip(p,r)]==flat
# Local and service implementations use the same channel conditional on each fault.
# Enumerate joint fault, observed count, action and outcome in both descriptions.
def records(source,arithmetic,service):
    a=arithmetic if service is None else service
    return [mass*half*half*(q if y else 1-q)
            for fault,law in enumerate([a,source]) for mass in law
            for repair in (0,1) for q in [F(83,100)+gap*(fault==repair)] for y in (0,1)]
for u in laws:
    cnt=B if u is laws[1] else G
    down=[2*g*b for g,b in zip(cnt,u)]
    up=[2*g*(1-b) for g,b in zip(cnt,u)]
    assert sum(up)==sum(down)==1
    assert records(up,down,None)==records(up,None,down)
    assert all((a+b)/2==g for a,b,g in zip(up,down,cnt))
    if u==flat: assert up==down==cnt
write('distributions.csv','law k mass_rational posterior_rational p_arithmetic repair_arithmetic repair_source',
      ((name,k,str((B if i==1 else G)[k]),str(u[k]),float(u[k]),
        float(base+odds(u)[k]),float(base-odds(u)[k]))
       for i,(name,u) in enumerate(zip(names,laws)) for k in N))
with (out/'kernel.dat').open('w') as file:
    for k in N:
        print(*map(float,[G[k],B[k],odds(p)[k],odds(v)[k]]),file=file)
C=value(p,0)/2
S=(value(v,0)-value(v,1))/2
assert C>0 and S>0
write('ceilings.csv','contrast rational points',[(label,str(x),float(x)) for label,x in
    [('C_abstain',2*C),('C_distrust',C),('C_sign',zero),('Cstar_sign',S),('Cstar_changed',2*S)]])
def kl(a,b):
    return a*math.log(a/b)+(1-a)*math.log((1-a)/(1-b))
def rate(new,old):
    return math.fsum(float(g)*kl(float(base+s*a),float(base+s*b))/8
                     for g,a,b in zip(G,odds(new),odds(old)) for s in (-1,1))
rates=[]
with Path(__file__).with_name('reference_rates.csv').open() as f:
    refs=list(csv.DictReader(f))
assert len(refs)==6
for label,u in [('C',r),('Cstar',v),('D',weak)]:
    for direction,new,old in [('enter',u,p),('return',p,u)]:
        x=rate(new,old)
        ref=refs[len(rates)]
        assert x>0
        rates.append([label,direction,x,math.log(20)/x,float(ref['nats_per_decision']),
                      float(ref['decisions_to_20to1'])])
write('rates.csv','cell direction kl_new_given_old_nats decisions reference_nats reference_decisions',rates)
M=max(32,math.ceil(8*max(t[3] for t in rates)/2048))
assert M==67 and M*8*2048*2048*6==13488881664
write('checks.csv','test passed',[(s,True) for s in
    ('all_36_swaps_preserve_G','unique_04','two_preferences','price_margins','global_sign_C',
     'stronger_direction_Cstar','B_and_E_independent','matched_D_E','joint_service_equivalence',
     'regime_blind_counts','positive_ceiling','timing_and_budget')])
print('U',float(C),float(S),'mean blocks',M,'rates',rates,flush=True)
