"""Fit predictive laws and two table controls using only explored paths and actions."""
import numpy as np
from scipy.special import logsumexp,softmax
from .world import H,P,index,grids,likelihood,TRAIN,BASE,sample,REPAIR

STARTS,STEPS = 4,60
FEE = np.array([0.,REPAIR,REPAIR])


def beliefs(prior,emit,reward):
    past = likelihood(H,emit[:,0])
    weights = past.T*prior
    mass = weights.sum(1)
    z = weights/mass[:,None]
    outcome = np.stack([likelihood(P,emit[:,j]) for j in (1,2)],axis=1)
    prob = np.einsum('ik,kjl->ijl',z,outcome)
    post = z[:,None,None,:]*outcome.transpose(1,2,0)[None,:,:,:]/prob[:,:,:,None]
    np.testing.assert_allclose(prob.sum(2),1.)
    np.testing.assert_allclose(post.sum(3),1.)
    return (z@reward,prob,post@reward),mass,post


def plan(model,cost):
    before,prob,after = model
    values = after-FEE
    fallback = before-FEE
    continuation = (prob*values.max(3)).sum(2)-cost
    q = np.column_stack([fallback.max(1),continuation])
    return q.argmax(1),fallback.argmax(1),values.argmax(3),q


def counts(h,j,p,a,y,tally=False):
    i = index(h,H,tally)
    k = index(p,P,tally)
    shape = (2*H+1,2,2*P+1,3) if tally else ((H+1)**2,2,(P+1)**2,3)
    idx = np.ravel_multi_index((i,j,k,a),shape)
    def table(weight):
        return np.bincount(idx,weights=weight,minlength=np.prod(shape)).reshape(shape)
    return table(None),table(y)


def empirical(n,s):
    # Same planner. Estimate each return directly. Shrink sparse cells towards
    # the action mean at this history. Learn packet probabilities by frequency.
    pre = (s.sum((1,2))+1)/(n.sum((1,2))+2)
    after = (s+8*pre[:,None,None,:])/(n+8)
    prob = n.sum(3)+.1
    return pre,prob/prob.sum(2,keepdims=True),after


def fit_law(seed,frequency):
    i,j,k = np.indices(frequency.shape).reshape(3,-1)
    x = np.zeros((len(i),3,2))
    x[:,0] = grids(H)[i]
    x[np.arange(len(i)),j+1] = grids(P)[k]
    total = np.zeros_like(x)
    total[:,0] = H
    total[np.arange(len(i)),j+1] = P
    ones = x.reshape(len(i),-1)
    zeros = (total-x).reshape(len(i),-1)
    params = []
    for start in range(STARTS):
        rng = np.random.default_rng(5520000+10*seed+start)
        p = rng.uniform(.12,.88,(4,6))
        prior = np.full(4,.25)
        trace = []
        for step in range(STEPS+1):
            logits = ones@np.log(p.T)+zeros@np.log1p(-p.T)+np.log(prior)
            trace.append(-frequency.ravel()@logsumexp(logits,axis=1)/TRAIN)
            if step==STEPS:
                break
            w = softmax(logits,axis=1)*frequency.ravel()[:,None]
            p = (w.T@ones+.5)/(w.T@(ones+zeros)+1.)
            prior = (w.sum(0)+1)/(TRAIN+4)
        params.append((prior,p.reshape(4,3,2),trace))
    return [np.stack(v) for v in zip(*params)]


def fit(seed):
    rng = np.random.default_rng(5510000+seed)
    h,all_p,all_y = sample(rng,BASE,False)
    j = rng.integers(2,size=TRAIN)
    a = rng.integers(3,size=TRAIN)
    p = all_p[np.arange(TRAIN),j]
    y = all_y[np.arange(TRAIN),a]
    n,s = counts(h,j,p,a,y)
    tn,ts = counts(h,j,p,a,y,True)
    priors,emissions,loss = fit_law(seed,n.sum(3))
    best = loss[:,-1].argmin()
    prior,emit = priors[best],emissions[best]
    post = beliefs(prior,emit,np.zeros((4,3)))[2]
    z = post.reshape(-1,4)
    weights = []
    for b in range(3):
        cross = (z.T*n[:,:,:,b].ravel())@z
        weights.append(np.linalg.solve(cross+np.eye(4),z.T@s[:,:,:,b].ravel()))
    reward = np.clip(np.stack(weights,axis=1),0,1)
    assert np.isfinite(loss).all() and n.sum()==tn.sum()==TRAIN
    params = dict(priors=priors,emissions=emissions,loss=loss,selected=best,reward=reward,
                  raw_n=n,raw_s=s,tally_n=tn,tally_s=ts)
    models = dict(active=beliefs(prior,emit,reward)[0],direct=empirical(n,s),tally=empirical(tn,ts))
    return params,models
