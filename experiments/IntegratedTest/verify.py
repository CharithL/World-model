from test import *
import csv
r=np.random.default_rng(7712)
states=np.array(list(it.product([-1.,1.],repeat=N)))
for _ in range(12):
 path=r.permutation(N)
 w=np.zeros((N,N));w[path[1:],path[:-1]]=r.uniform(.65,.85,N-1)*r.choice([-1,1],N-1)
 for b in [w,w.T]:
    for action,mu in zip(D,rollout(b,D)):
        mass=np.where(action!=0,states==action,(1+states*(states@b.T))/2).prod(1)
        assert np.isclose(mass.sum(),1) and np.allclose(mass@states,mu)
    assert np.allclose(fit(np.linalg.inv(I-b)),b,atol=.001)
vals=defaultdict(list)
for row in csv.DictReader(open('hidden.csv')):
 if row['steps']=='8': vals[row['strategy']].append(float(row['correct_graph']))
diff=np.array(vals['active'])-vals['random']
print('Active minus random, 95% paired bootstrap',np.percentile(r.choice(diff,(5000,100)).mean(1),[2.5,97.5]))
print('Enumeration checks passed')
