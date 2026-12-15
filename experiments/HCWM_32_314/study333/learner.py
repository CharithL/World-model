"""Finite empirical models fitted only to the observations and payoffs of executed actions."""
import numpy as np
from .world import World,TRAIN,BATCH,PROBES,draw,state,encode

X = np.arange(16)[:,None]
G = np.arange(2)[None,:]


def counts(shape,index,events):
    ids = np.ravel_multi_index(tuple(v.ravel() for v in index),shape)
    n = np.bincount(ids,minlength=np.prod(shape)).reshape(shape)
    k = np.bincount(ids,weights=events.ravel(),minlength=np.prod(shape)).reshape(shape)
    assert (k<=n).all() and n.sum()==events.size
    return np.stack([n,k]).astype(np.int64)


def observe_log(log):
    x,g,a,k,u,r = log
    payoff = counts((16,5,2,2),[x,k,g,u],r)
    selected = a>0
    pulse = PROBES[a[selected]]
    y = k[selected]-1-2*pulse
    assert np.isin(y,[0,1]).all()
    feedback = counts((16,2),[x[selected],pulse],y)
    return payoff,feedback


def probability(count):
    return (count[1]+1.)/(count[0]+2.)


def tables(payoff,feedback):
    est = probability(payoff)
    p = probability(feedback)
    # Expected payoff from the best final action conditional on each possible new reading.
    terminal = est.max(-1)
    q = [terminal[:,0]]
    for z in range(2):
        w = p[:,z,None]
        q.append((1-w)*terminal[:,1+2*z]+w*terminal[:,2+2*z])
    return est,p,np.stack(q,axis=-1)


def plan(q,x,g,cost):
    a = q[x[:,0],g[:,0]]
    b = q[x[:,1],g[:,1]]
    skip = a[:,0]+b[:,0]
    i,j = a[:,1:].argmax(1),b[:,1:].argmax(1)
    best = a[:,1:].max(1)+b[:,1:].max(1)
    return np.where(best-skip>2*cost,encode(i,j),0)


def decide(est,x,g,k):
    values = est[x,k,g]
    return values.argmax(-1),values.max(-1)


def direct(logs):
    # Cross-fitted Monte Carlo action values. On the other half keep decisions whose
    # uniform random command on this axis matched the learned terminal policy.
    halves = [tuple(np.concatenate(a) for a in zip(*part)) for part in (logs[:2],logs[2:])]
    val = np.zeros((2,16,2,3),np.int64)
    for a,b in (halves,halves[::-1]):
        est = tables(*observe_log(a))[0]
        x,g,act,k,u,r = b
        predicted,_ = decide(est,x,g,k)
        use = predicted==u
        branch = np.where(k==0,0,1+(k-1)//2)
        val += counts((16,2,3),[x[use],g[use],branch[use]],r[use])
    assert val[0].min()>0
    return val


def fit(seed,passive=False):
    rng = np.random.default_rng((5130000 if passive else 5110000)+seed)
    logs,learning = [],[]
    payoff = np.zeros((2,16,5,2,2),np.int64)
    feedback = np.zeros((2,16,2),np.int64)
    for epoch in range(4):
        w = World(draw(rng,BATCH),TRAIN,rng.integers(2,size=(BATCH,2)))
        x,g = state(w.sense),w.sense.goal
        est,p,q = tables(payoff,feedback)
        a = rng.integers(5,size=BATCH)
        if epoch and not passive:
            a = np.where(rng.random(BATCH)<.25,plan(q,x,g,.05),a)
        k = w.sample(a)
        u = rng.integers(2,size=(BATCH,2))
        r = w.reward(u)
        selected = a>0
        z = PROBES[a[selected]]
        y = k[selected]-1-2*z
        learning.append([epoch,selected.mean(),((p[x[selected],z]-y)**2).mean(),
                         ((est[x,k,g,u]-r)**2).mean(),r.mean()])
        log = (x,g,a,k,u,r)
        logs.append(log)
        a1,b1 = observe_log(log)
        payoff += a1
        feedback += b1
    assert payoff[0].min()>0 and feedback[0].min()>0
    result = dict(payoff=payoff,feedback=feedback,learning=np.array(learning))
    if not passive:
        result['direct'] = direct(logs)
    return result


def train(seed,out):
    main = fit(seed)
    passive = fit(seed,True)
    np.savez(out/f'model{seed:02}.npz',**main,**{'passive_'+k:v for k,v in passive.items()})
    return main,passive
