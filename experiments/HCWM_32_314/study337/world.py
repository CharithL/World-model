"""An ordinary path through two stages and an optional path through memory alone."""
import numpy as np
from scipy.stats import binom

SEEDS = 40
TRAIN = 65536
N = 4096
BASE = (.02,.38)
TRANSFER = (.08,.30)
MODES = np.array([[0,0],[0,1],[1,0],[1,1]])  # high storage, high external
H,P = 6,4                # each of the two transmitted signs, per packet
COST = .025
REPAIR = .05
NOISE = .04
FEEDBACK = .04


def grids(n):
    return np.indices((n+1,n+1)).reshape(2,-1).T


def index(count,n,tally=False):
    if tally:
        return count[:,0]+n-count[:,1]
    return count[:,0]*(n+1)+count[:,1]


def likelihood(n,prob):
    # Output count law for a packet of n zeros and n ones.
    return binom.pmf(grids(n)[None,:,:],n,prob[:,None,:]).prod(-1)


def generative(rates,alias):
    m,e = np.array(rates)[MODES].T
    total = m+e-2*m*e
    def receive(rate):
        return np.column_stack([rate,1-rate])
    emission = np.stack([receive(total),receive(m if not alias else total),receive(total)],axis=1)
    fail = np.column_stack([total,NOISE+e-2*NOISE*e,NOISE+m-2*NOISE*m])
    return emission,1-FEEDBACK-(1-2*FEEDBACK)*fail


def sample(rng,rates,paired,alias=False):
    n = N if paired else TRAIN
    flags = np.tile(MODES,(n,1)) if paired else rng.integers(2,size=(n,2))
    def draw(*shape):
        u = rng.random((n,)+shape)
        return np.repeat(u,4,axis=0) if paired else u
    def faults(*shape):
        # Couple the same physical errors across the two single-high cases.
        a,b = draw(*shape),draw(*shape)
        f = flags.reshape((-1,2)+(1,)*len(shape))
        swap = f[:,0]<f[:,1]
        m = np.where(swap,b,a)<np.array(rates)[f[:,0]]
        e = np.where(swap,a,b)<np.array(rates)[f[:,1]]
        return m,e
    def packet(k,internal):
        m,e = faults(2,k)
        sent = np.array([False,True])[None,:,None]
        out = sent^m if internal and not alias else sent^e^m
        return out.sum(2)
    history = packet(H,False)
    probes = np.stack([packet(P,True),packet(P,False)],axis=1)
    # Terminal physical trial. Only the repaired reference and fresh motion
    # enter the fixed steering rule. All choices precede their realization.
    s,b,g = [draw()<.5 for _ in range(3)]
    m,e = faults()
    backup = draw()<NOISE
    refs = np.column_stack([s^e^m,s^e^backup,s^backup^m])
    cmd = (refs^(s^b)[:,None]^g[:,None]).astype(int)
    displacement = 1+(1-2*b[:,None].astype(int))*(2-4*cmd)
    token = (((displacement<0)==g[:,None])^(draw()[:,None]<FEEDBACK)).astype(int)
    if paired:
        for v in (history,probes[:,1],cmd[:,0],token[:,0]):
            assert np.array_equal(v[1::4],v[2::4])
        if alias:
            assert np.array_equal(probes[1::4],probes[2::4])
        assert np.array_equal(token[1::4,1],token[2::4,2])
        assert np.array_equal(token[2::4,1],token[1::4,2])
    return history,probes,token
