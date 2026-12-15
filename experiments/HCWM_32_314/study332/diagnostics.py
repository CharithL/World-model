"""Frozen network and matched comparators. Only Platt calibration uses validation labels."""
from pathlib import Path
import numpy as np
from scipy.special import expit, logit

from study325.data import N, I
from study330.study import load
from study331.controls import last_match
from study331.learner import decode, Tracker, features
from study331.evaluate import predict
from study332.world import World, MODES


def models():
    for r, (_, dec) in enumerate(load()):
        yield r, Tracker.load(Path('study331/results')/f'tracker{r}.npz'), dec


def known(w, past, schedule):
    # Joint posterior over changed flag, regime and route. A change is certain.
    lo, hi = (16,28) if schedule=='standard' else (10,15)
    body = np.array([.32,.025])[None,None,:,None]
    sensor = np.array([.025,.32])[None,None,:,None]
    p = np.zeros((N,2,2,2))
    p[:,0] = .25
    history = np.empty((N,49))
    matches = (w.response==past[:,:,None]).all(3)
    for j in range(49):
        if j:
            if lo<=j<=hi:
                h = 1./(hi+1-j)
                p[:,1] += h*p[:,0,::-1]
                p[:,0] *= 1-h
            flip = (w.tag[:,j]!=w.tag[:,j-1])[:,None,None,None]
            p = (p*(1-body)*np.where(flip,sensor,1-sensor)
                 +p[...,::-1]*body*np.where(flip,1-sensor,sensor))
        p /= p.sum((1,2,3),keepdims=True)
        history[:,j] = (p[...,0]-p[...,1]).sum((1,2))
        if j<48:
            p *= matches[:,j,None,None,:]
            mass = p.sum((1,2,3),keepdims=True)
            assert (mass>0).all()
            p /= mass
    assert np.isfinite(history).all()
    return history


def covariates(g):
    return np.column_stack([np.ones(len(g)), logit(np.clip((1.+g.astype(float))/2,1.e-5,1-1.e-5))])


def platt(g, target):
    x = covariates(g)
    beta = np.zeros(2)
    for _ in range(30):
        p = expit(x@beta)
        grad = x.T@(p-target)
        h = x.T@(x*(p*(1-p))[:,None])
        step = np.linalg.solve(h+1.e-8*np.eye(2), grad)
        beta -= step
        if abs(step).max()<1.e-9:
            break
    assert np.isfinite(beta).all() and abs(x.T@(expit(x@beta)-target)).max() < 1.e-4
    return beta


def calibrate(tmp,out):
    parts = [[] for _ in range(4)]
    for pair in range(8,12):
        w = World(tmp,pair)
        for r,net,dec in models():
            fc = decode(w.scores,dec)
            for key in MODES:
                route,past = w.path(key,'standard')
                online = predict(net,w.tag,past,fc)[:,-1]
                blend = last_match(w.tag,past,fc)[0]['blend'][:,-1]
                parts[r].append(np.stack([online,blend,1-route[:,-1]]))
    coefs = []
    for block in parts:
        a,b,y = np.concatenate(block,axis=1)
        coefs.append([platt(a,y),platt(b,y)])
    np.save(out/'calibration.npy',np.array(coefs))


def traces(w,net,past,fc):
    simple, _ = last_match(w.tag,past,fc)
    online = predict(net,w.tag,past,fc)
    swapped = predict(net,w.tag,past,fc[:,:,::-1])
    rev = last_match(w.tag,past,fc[:,:,::-1])[0]['blend']
    np.testing.assert_allclose(rev,-simple['blend'],atol=1.e-6)
    return dict(**simple,online=online,hard=np.sign(online),swap=-swapped)


def stress(w,net,past,fc,baseline,rep):
    # Do not alter world, alignment masks or observed responses.
    broken = np.where(w.noise[:,:,None,None],-fc,fc)
    bad = predict(net,w.tag,past,broken)[:,-1]
    control = last_match(w.tag,past,broken)[0]['blend'][:,-1]
    empty = predict(net,w.tag,past,np.zeros_like(fc))[:,-1]
    blind = predict(net,np.zeros_like(w.tag),past,fc)[:,-1]
    x = features(w.tag,past,fc)
    other = np.where(w.informative[:,:,None], 0., past)
    # Derive the opposite response without giving it to the deployed selector.
    opp = w.response.sum(2)-past
    assert np.array_equal(other[~w.informative],opp[~w.informative])
    twin = features(w.tag,opp,fc)
    q = w.tag[:,-1]
    h = net.stream(x)
    np.testing.assert_allclose(net.query(h,q),baseline,atol=3.e-6)
    rng = np.random.default_rng(4490000+w.pair*10+rep)
    donor = rng.permutation(N)
    shuffled = rng.permutation(N)
    return dict(degraded=bad, degraded_blend=control, no_scores=empty, no_tag=blind,
                reset4=net.query(net.stream(x[:,-4:]),q),
                twin=net.query(net.stream(twin),q),donor=net.query(h[donor],q),
                shuffled=baseline[shuffled],equal=np.zeros(N))


def query_weights(tr, w, past, fc, t, beta, truth, oracle):
    methods = {k:a[I,t] for k,a in tr.items()}
    for k in ('online','blend'):
        methods['cal_'+k] = 2*expit(covariates(methods[k])@beta[int(k=='blend')])-1
    ix = t[:,None]-8+np.arange(8)
    recent = np.where(fc[I[:,None],ix]>0,1.,-1.)
    diff = (recent[:,:,0]-recent[:,:,1])*past[I[:,None],ix]
    vote = diff.sum(2)*w.tag[I[:,None],ix]*w.tag[I,t,None]
    methods.update(count=np.sign(vote.sum(1)),one_bit=np.sign(diff[:,-1].sum(1)),
                   true_route=1-2*truth,filter=oracle[I,t])
    return methods
