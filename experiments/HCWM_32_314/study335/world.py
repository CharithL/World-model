"""Context and experience panels for 3.35. No trial-level fault warning exists."""
import numpy as np
from study333.world import draw, World, Sense, state, GOALS, SEEDS, ETA, PROBES
from study334.model import M, N, BASE, PRIMARY, COSTS, BATCH

Q = .10
BIAS = .80
WINDOW = 7
HAZARD = .03
PANELS = dict(base=(BIAS,Q), symmetric=(.5,Q), reversed=(.2,Q),
              weaker=(.65,Q), stronger=(.9,Q), more_faults=(BIAS,.15))


class Trials:
    def __init__(self,rng,n,swap,history=False,test=False):
        # Two independent sections, also used as donors for the shuffled comparison.
        assert n%8==0
        self.history = history
        w = WINDOW if history else 0
        length = n//2+w
        size = 2*length
        self.ix = np.arange(size).reshape(2,length)[:,w:].ravel()
        (self.old,starts),self.u = draw(rng,size)
        if history:
            toggles = rng.random((2,length,2))<HAZARD
            toggles[:,0] = False
            walk = toggles.cumsum(1)%2
            self.fav = (walk^starts.reshape(2,length,2)[:,:1]).reshape(size,2)
        else:
            self.fav = starts
        # Unordered anonymous labels. The mapping is reversed for half of the agents.
        self.labels = self.fav[self.ix]^swap
        self.goals = np.tile(GOALS,(n//4,1)) if test else rng.integers(2,size=(n,2))
        self.unusual,self.shock = rng.random((2,size,2))
        self.explore = rng.integers(5,size=n),rng.integers(2,size=(n,2))

    def episode(self,bias=BIAS,q=Q):
        return Episode(self,bias,q)


class Episode:
    def __init__(self,t,bias,q):
        ix = t.ix
        sensor = t.fav^(t.unusual>=bias)
        # The hidden context affects orientation only. It never changes failure rates.
        bodies = np.stack([t.old[ix],sensor[ix]])
        self.g = t.goals
        self.plant = World((bodies,t.u[:,ix]),(BASE[0],M,BASE[1]),self.g)
        self.common = t.shock[ix]<q
        bits = self.plant.sense.history.copy()
        bits[:,:,:2] ^= self.common[:,:,None]
        self.sense = Sense(bits,self.g)
        self.x = state(self.sense)
        self.first = bits[:,:,0]
        self.agree = self.first==bits[:,:,1]
        self.favored = t.fav[ix]^int(bias<.5)
        self.typical = self.first==self.favored
        self.wrong = self.first!=sensor[ix]
        if t.history:
            # The same first copy as in the current record, but strictly PRIOR positions.
            first = sensor^(t.u[1]<BASE[1])^(t.u[2]<M)^(t.shock<q)
            assert np.array_equal(first[ix],self.first)
            past = ix[:,None]-np.arange(1,WINDOW+1)
            assert ((past//(len(first)//2))==(ix//(len(first)//2))[:,None]).all()
            self.feature = first[past].sum(1)
        else:
            self.feature = t.labels
        self.shuffled = np.roll(self.feature,len(ix)//2,axis=0)
        assert np.array_equal(np.sort(self.shuffled,axis=0),np.sort(self.feature,axis=0))
        self.full = self.x+16*self.feature
        self.permuted = self.x+16*self.shuffled
        self.explore = t.explore

    def log(self):
        a,u = self.explore
        return self.g,a,self.plant.sample(a),u,self.plant.reward(u)
