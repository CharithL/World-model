"""Action-gated Hebbian world model. Python 3.10+, no dependencies.
Run python hebbian_world.py to reproduce tests. Import Agent for new observations.
The learner knows the chain skeleton and the three candidate orientations.
Each hypothesis has separate binary population codes and plastic weights.
Exact Bayesian competition and causal interventions are engineered.
"""
from itertools import product
from math import exp, log, prod
from random import Random
from statistics import mean, stdev
from copy import deepcopy

# Index of the parent of each variable, or None for a root.
GRAPHS = [(None,0,1),(1,None,1),(1,2,None)]
NAMES = ['X -> Y -> Z','X <- Y -> Z','X <- Y <- Z']
STATES = list(product(range(2),repeat=3))

class Circuit:
    def __init__(self, parents):
        self.parents = parents
        # Equal total prior mass per variable makes passive data score-equivalent.
        self.syn = [[[2,2]] if p is None else [[1,1],[1,1]] for p in parents]
        self.score = 0.

    def active(self,s,target):
        for i,p in enumerate(self.parents):
            if i != target:  # suppress the forced node's incoming mechanism
                yield self.syn[i][0 if p is None else s[p]], s[i]

    def observe(self,s,target):
        for row,b in self.active(s,target):
            self.score += log(row[b]/sum(row))  # before learning
            row[b] += 1  # one-hot pre x post coactivity

    def mass(self,s,action):
        if action and s[action[0]] != action[1]:
            return 0.
        return prod(row[b]/sum(row) for row,b in
                    self.active(s,action[0] if action else None))

class Agent:
    def __init__(self):
        self.circuits = [Circuit(g) for g in GRAPHS]

    def observe(self,s,target=None):
        """s=(X,Y,Z). target=0,1,2 for a randomized clamp, None for passive."""
        if s not in STATES or target not in (None,0,1,2):
            raise ValueError('Expected 3 binary observations and a valid target')
        for c in self.circuits:
            c.observe(s,target)

    def weights(self):
        peak=max(c.score for c in self.circuits)
        q=[exp(c.score-peak) for c in self.circuits]
        return [v/sum(q) for v in q]

    def predict(self,node,action=None,evidence=None):
        """P(node=1 | evidence, do(action)). Example action=(0,1), evidence={1:0}."""
        w=self.weights()
        num=den=0.
        for s in STATES:
            if any(s[i]!=v for i,v in (evidence or {}).items()):
                continue
            m=sum(a*c.mass(s,action) for a,c in zip(w,self.circuits))
            num+=m*s[node]
            den+=m
        if not den:
            raise ValueError('Impossible evidence')
        return num/den

# Environment only. Roots fair, edges independently flip with probability noise.
def world(k,u,action=None,noise=.1):
    s=[None]*3
    for i in ((0,1,2),(1,0,2),(2,1,0))[k]:
        p=GRAPHS[k][i]
        s[i]=(action[1] if action and i==action[0] else
              int(u[i]<.5) if p is None else s[p]^int(u[i]<noise))
    return tuple(s)

def truth(k,node,action,noise=.1):
    # Exact marginal by enumeration independent of the learned circuits.
    def mass(s):
        return prod(int(s[i]==action[1]) if i==action[0] else
                    .5 if p is None else noise if s[i]!=s[p] else 1-noise
                    for i,p in enumerate(GRAPHS[k]))
    return sum(mass(s)*s[node] for s in STATES)

QUERIES=[(i,(j,b)) for j in (0,2) for b in (0,1) for i in range(3) if i!=j]
TRUE=[[truth(k,*q) for q in QUERIES] for k in range(3)]

def run(seeds=40,passive=400,probes=32):
    results={name:[] for name in ('passive','gate removed','action gated')}
    for seed in range(seeds):
        rng=Random(seed)
        def draws(): return [rng.random() for _ in range(3)]
        base=Agent()
        # Same passive sample in all worlds. Their joint distributions coincide.
        for _ in range(passive): base.observe(world(0,draws()))
        assert max(base.weights())-min(base.weights())<1e-8
        if seed==0: print('Passive P(Z=1 | X=1)',round(base.predict(2,evidence={0:1}),3))
        for k in range(3):
            gated,blind=deepcopy(base),deepcopy(base)
            for _ in range(probes):
                s=world(k,draws(),(1,rng.randrange(2)))
                gated.observe(s,1)
                blind.observe(s)
            if seed==0:
                print(NAMES[k], 'posterior', [round(x,4) for x in gated.weights()],
                      'P(Z=1 | do(X=1))',round(gated.predict(2,(0,1)),3))
            for vals,a in zip(results.values(),(base,blind,gated)):
                w=a.weights()
                best=[i for i,x in enumerate(w) if max(w)-x<1e-8]
                err=mean(abs(a.predict(*q)-v) for q,v in zip(QUERIES,TRUE[k]))
                vals.append((int(k in best)/len(best),err))
    print(seeds,'seeds x 3 worlds;',passive,'passive,',probes,'randomized Y trials')
    for name,rows in results.items():
        acc,err=zip(*rows)
        per_seed=[mean(err[j:j+3]) for j in range(0,len(rows),3)]
        print(f'{name:14} orientation accuracy {mean(acc):.3f} (fractional ties), '
              f'held-out MAE {mean(err):.4f}, SD across seeds {stdev(per_seed):.4f}')

if __name__=='__main__':
    for c in Agent().circuits:
        for action in [None,(0,1),(1,0),(2,1)]:
            assert abs(sum(c.mass(s,action) for s in STATES)-1)<1e-10
    assert abs(truth(0,2,(0,1))-.82)<1e-10
    assert abs(truth(2,2,(0,1))-.5)<1e-10
    a=Agent()
    a.observe((1,1,0),1)
    assert a.circuits[0].syn[1]==[[1,1],[1,1]]
    assert a.circuits[0].syn[2][1]==[2,1]
    run()
