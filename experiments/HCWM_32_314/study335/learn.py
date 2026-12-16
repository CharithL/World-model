"""Supervision consists only of executed sensor readings and earned tokens."""
import numpy as np
from study333.learner import counts, probability, tables, decide
from study334.model import parameters, add
from .world import BATCH,WINDOW,Trials


def direct(parts,logs,size):
    # Two-fold cross-fitting, identical terminal policy and information at evaluation.
    result = np.zeros((2,size,2,3),np.int64)
    for t in (0,1):
        motor = tables(*add(parts[2*t:2*t+2]))[0]
        for x,(g,a,k,u,r) in logs[2-2*t:4-2*t]:
            kept = decide(motor,x,g,k)[0]==u
            branch = (k+1)//2
            result += counts((size,2,3),[x[kept],g[kept],branch[kept]],r[kept])
    return result


def fit(seed,history):
    swap = seed%2
    rng = np.random.default_rng((5320000 if history else 5310000)+seed)
    size = 16*(WINDOW+1 if history else 2)
    arms = ['full','shuffled','blind','neutral','neutral_shuffled']
    parts = {k:[] for k in arms}
    logs,curve = [],[]
    for batch in range(4):
        t = Trials(rng,BATCH,swap,history)
        e,s = t.episode(),t.episode(.5)
        log,sham = e.log(),s.log()
        cases = dict(full=(e.full,log),shuffled=(e.permuted,log),blind=(e.x,log),
                     neutral=(s.full,sham),neutral_shuffled=(s.permuted,sham))
        logs.append(cases['full'])
        for name,(x,z) in cases.items():
            g,a,k,u,r = z
            new = parameters(x,z,16 if name=='blind' else size)
            prev = add(parts[name]) if batch else tuple(np.zeros_like(v) for v in new)
            motor,p,_ = tables(*prev)
            rest = (k==1)|(k==2)
            observed = x[rest]
            error = p[observed,0]-(k[rest]-1)
            curve.append(dict(seed=seed,batch=batch,arm=name,rest_brier=(error**2).mean(),
                              token_brier=((motor[x,k,g,u]-r)**2).mean()))
            parts[name].append(new)
    save,models = {},{}
    for name,data in parts.items():
        a,b = add(data)
        save[name+'_payoff'],save[name+'_feedback'] = a,b
        models[name] = tables(a,b)
    save['direct'] = direct(parts['full'],logs,size)
    models['direct'] = (*models['full'][:2],probability(save['direct']))
    # Inspect how often the learned model expects a positive sensor sign bit at rest.
    # Average over the actual training histories conditional on each feature.
    raw = save['full_feedback'][:,:,0].reshape(2,-1,16)
    prior = (models['full'][1][:,0].reshape(-1,16)*raw[0]).sum(1)/raw[0].sum(1)
    if not history and swap:
        prior = prior[::-1]
    return save,models,curve,prior
