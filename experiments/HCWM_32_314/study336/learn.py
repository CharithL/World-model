"""Four anonymous components inferred from past measurements. No fault supervision."""
import numpy as np
from scipy.special import softmax,logsumexp
from .world import TRAIN,BASE,L,SYMBOLS,practice,final,histograms

K = 4
EPOCHS = 36
STARTS = 3
TRI = np.triu_indices(16)


def fit_mixture(rng,x):
    # Conditional distribution of (stored sign, motion, fresh result) per probe kind.
    logp = np.log(softmax(rng.normal(0,.35,size=(K,2,8)),axis=2))
    ids = np.array([np.flatnonzero(((SYMBOLS>>2)&1)==i) for i in range(2)])
    emission = np.empty((K,16))
    emission[:,ids] = logp
    logmix = np.full(K,-np.log(K))
    loss = []
    for step in range(EPOCHS+1):
        scores = x@emission.T+logmix
        loss.append(-logsumexp(scores,axis=1).mean())
        if step==EPOCHS:
            break
        weight = softmax(scores,axis=1)
        bins = (weight.T@x)[:,ids]+.5
        emission[:,ids] = np.log(bins/bins.sum(-1,keepdims=True))
        logmix = np.log((weight.sum(0)+1)/(len(x)+K))
    assert np.isfinite(loss).all()
    return emission,logmix,np.array(loss)


def stream(seq,params):
    # No supplied count or mismatch detector at evaluation.
    emit = params['emissions'][params['selected']]
    prior = params['mix'][params['selected']]
    scores = np.tile(prior,(len(seq),1))
    for symbols in seq.T:
        scores += emit[:,symbols].T
    return softmax(scores,axis=1)


def regression(features,a,tokens,reg):
    weights = []
    for j in range(3):
        x = features[a==j]
        y = tokens[a==j]
        weights.append(np.linalg.solve(x.T@x+reg*np.eye(x.shape[1]),x.T@y))
    return np.stack(weights,axis=1)


def design(x):
    # Direct payoff control with all single and pairwise raw-symbol frequencies.
    z = (x-2*L/16)/np.sqrt(L)
    return np.column_stack([np.ones(len(z)),z,z[:,TRI[0]]*z[:,TRI[1]]])


def fit(seed):
    rng = np.random.default_rng(5410000+seed)
    seq,modes = practice(rng,BASE,False)
    x = histograms(seq)
    assigned = rng.integers(3,size=TRAIN)
    realized = final(rng,BASE,modes,False)[np.arange(TRAIN),assigned]
    starts = [fit_mixture(np.random.default_rng(5420000+10*seed+j),x) for j in range(STARTS)]
    emit,mix,loss = [np.stack(v) for v in zip(*starts)]
    k = int(loss[:,-1].argmin())
    params = dict(emissions=emit,mix=mix,loss=loss,selected=k)
    z = stream(seq,params)
    np.testing.assert_allclose(z,softmax(x@emit[k].T+mix[k],axis=1),atol=1.e-12)
    params['reward'] = regression(z,assigned,realized,1.)
    params['direct'] = regression(design(x),assigned,realized,3.)
    params['pooled'] = np.array([realized[assigned==i].mean() for i in range(3)])
    return params
