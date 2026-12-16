"""HCWM 3.34. Same two-axis steering plant, with common storage faults and a noisy cue."""
import numpy as np
from study333.world import World, Sense, draw, state, GOALS, PROBES, ETA, SEEDS
from study333.learner import counts, probability, tables, plan, decide

Q, M = .15, .10
BASE = (.20,.06)
TESTS = dict(base=BASE, quiet=(0.,.025), volatile=(.40,.125))
COSTS = (.025,.08,.12,.18)
PRIMARY = .12
N = 16384
BATCH = 65536
REGIMES = {'valid':(.8,.2),'useless':(.5,.5),'reverse':(.2,.8)}
# Additional adaptation test, fixing the cue frequency at .5 in every regime.
BAL = {label:(d,(.5-Q*d)/(1-Q)) for label,d in [('valid',.8),('useless',.5),('reverse',.2)]}


class Episode:
    def __init__(self,rng,n,rates=BASE,test=False,raw=None):
        if raw is None:
            goals = np.tile(GOALS,(n//4,1)) if test else rng.integers(2,size=(n,2))
            raw = (draw(rng,n),goals,rng.random((2,n,2)))
        draws,self.g,(coin,self.signal) = raw
        self.plant = World(draws,(rates[0],M,rates[1]),self.g)
        self.common = coin<Q
        self.clean = state(self.plant.sense)
        self.x = self.clean^(3*self.common)
        # Reconstruct the sensory interface, keeping the undamaged record private.
        bits = self.plant.sense.history.copy()
        bits[:,:,:2] ^= self.common[:,:,None]
        self.sense = Sense(bits,self.g)
        assert np.array_equal(state(self.sense),self.x)
        assert np.array_equal(self.x//4,self.clean//4)
        self.agree = (bits[:,:,0]==bits[:,:,1])
        assert np.array_equal(self.agree,self.plant.damage.sum(2)!=1)
        # Permute pairs of cues within goal, using one cycle per stratum. Never self-pair.
        self.donor = np.empty(n,int)
        for goal in GOALS:
            ix = rng.permutation(np.flatnonzero((self.g==goal).all(1)))
            self.donor[ix] = np.roll(ix,1)
        assert np.all(self.donor!=np.arange(n)) and np.array_equal(self.g[self.donor],self.g)

    def cue(self,law):
        return (self.signal < np.where(self.common,law[0],law[1])).astype(int)

    def shuffle(self,cue):
        z = cue[self.donor]
        assert np.array_equal(cue.sum(0),z.sum(0))
        return z

    def log(self,rng):
        # Uniform exploration. All learners get exactly the same chosen observations and rewards.
        a = rng.integers(5,size=len(self.x))
        k = self.plant.sample(a)
        u = rng.integers(2,size=self.g.shape)
        return (self.g,a,k,u,self.plant.reward(u))


def parameters(x,log,size=32):
    g,a,k,u,r = log
    payoff = counts((size,5,2,2),[x,k,g,u],r)
    chosen = a>0
    z = PROBES[a[chosen]]
    response = k[chosen]-1-2*z
    assert np.isin(response,[0,1]).all()
    feedback = counts((size,2),[x[chosen],z],response)
    return payoff,feedback


def add(parts):
    return tuple(np.sum(arrays,axis=0) for arrays in zip(*parts))


def direct(parts,logs):
    # Each disjoint exploration half defines the terminal rule for the other half.
    result = np.zeros((2,32,2,3),dtype=np.int64)
    for t in (0,1):
        est = tables(*add(parts[2*t:2*t+2]))[0]
        for x,(g,a,k,u,r) in logs[2-2*t:4-2*t]:
            keep = decide(est,x,g,k)[0]==u
            branch = (k+1)//2
            result += counts((32,2,3),[x[keep],g[keep],branch[keep]],r[keep])
    assert result[0].min()>0
    return result


def fit(seed):
    rng = np.random.default_rng(5210000+seed)
    parts = {k:[] for k in ['valid','useless','reverse','shuffled','blind']}
    direct_logs,curve = [],[]
    for t in range(4):
        e = Episode(rng,BATCH)
        log = e.log(rng)
        codes = {name:e.x+16*e.cue(law) for name,law in REGIMES.items()}
        codes['shuffled'] = e.x+16*e.shuffle(e.cue(REGIMES['valid']))
        codes['blind'] = e.x
        direct_logs.append((codes['valid'],log))
        for name,x in codes.items():
            part = parameters(x,log,16 if name=='blind' else 32)
            prev = add(parts[name]) if t else tuple(np.zeros_like(z) for z in part)
            est,p,q = tables(*prev)
            g,a,k,u,r = log
            probe = a>0
            z = PROBES[a[probe]]
            y = k[probe]-1-2*z
            curve.append([seed,name,t,((y-p[x[probe],z])**2).mean(),((r-est[x,k,g,u])**2).mean()])
            parts[name].append(part)
    result,models = {},{}
    for name,records in parts.items():
        params = add(records)
        assert all(a[0].min()>0 for a in params)
        for label,a in zip(('payoff','feedback'),params):
            result[name+'_'+label] = a
        models[name] = tables(*params)
    result['direct'] = direct(parts['valid'],direct_logs)
    models['direct'] = (*models['valid'][:2],probability(result['direct']))
    return result,models,curve
