"""Frozen decisions made before fresh readings. Hidden modes are for evaluation only."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from . import world as w
from .learn import fit,stream,design
from .audit import oracle,COSTS

PANELS = [('base',w.BASE),('transfer',w.TRANSFER),('symmetric',(.2,.2))]


def grade(tokens,action,pred,cost):
    a = action.reshape(-1,4)
    # Average over all permutations of this quartet's choices, keeping every cost.
    marginal = (a[:,:,None]==np.arange(3)).mean(1)
    gross = tokens[np.arange(len(action)),action]
    reassigned = (tokens.reshape(-1,4,3)*marginal[:,None,:]).sum(2).ravel()
    check = action>0
    rest = action==1
    motion = action==2
    data = dict(gross=gross,net=gross-cost*check,check=check,rest=rest,motion=motion,
                skip_error=1-tokens[:,0],reassigned=reassigned-cost*np.repeat(marginal[:,1:].sum(1),4))
    if pred is not None:
        data.update(risk=1-pred[:,0],brier=(pred[:,0]-tokens[:,0])**2)
    average = {k:v.mean() for k,v in data.items()}
    by_mode = [{k:v[j::4].mean() for k,v in data.items()} for j in range(4)]
    high_body,high_ref = by_mode[1:3]
    average.update(selectivity=.5*(high_ref['rest']-high_body['rest']
                                  +high_body['motion']-high_ref['motion']),
                   single=.5*(high_body['net']+high_ref['net']))
    return average,by_mode


def evaluate(folder,seed):
    params = fit(seed)
    np.savez_compressed(folder/f'model{seed:02}.npz',**params)
    rows,cells = [],[]
    for i,(panel,rates) in enumerate(PANELS):
        rng = np.random.default_rng(5430000+100*i+seed)
        seq,modes = w.practice(rng,rates,True)
        tokens = w.final(rng,rates,modes,True)
        z = stream(seq,params)
        # Same-condition donor from another quartet. For opposite, exchange
        # the two single-high conditions of those exact donors.
        same = np.roll(z.reshape(w.N,4,-1),1,axis=0)
        opposite = same[:,[0,2,1,3],:]
        d = w.evidence(seq)
        scores = dict(active=z@params['reward'],same=same.reshape(z.shape)@params['reward'],
                      opposite=opposite.reshape(z.shape)@params['reward'],
                      direct=design(w.histograms(seq))@params['direct'],
                      pooled=np.broadcast_to(params['pooled'],tokens.shape),
                      ideal=oracle(rates)[0][d[:,0],d[:,1]])
        fixed = dict(tally=np.where(d.max(1)>=3,1+d.argmax(1),0),
                     skip=np.zeros(len(z),dtype=int),rest=np.ones(len(z),dtype=int),
                     motion=np.full(len(z),2,dtype=int))
        for cost in COSTS:
            for method in [*scores,*fixed]:
                if method in scores:
                    pred = np.clip(scores[method],0,1)
                    action = (pred-np.array([0.,cost,cost])).argmax(1)
                else:
                    pred,action = None,fixed[method]
                avg,groups = grade(tokens,action,pred,cost)
                meta = dict(seed=seed,panel=panel,cost=cost,method=method)
                rows.append(dict(**meta,**avg))
                if cost==w.PRICE:
                    for (m,b),group in zip(w.FLAGS,groups):
                        cells.append(dict(**meta,reference=m,body=b,**group))
    pd.DataFrame(rows).to_csv(folder/f'arms{seed:02}.csv',index=False)
    pd.DataFrame(cells).to_csv(folder/f'cells{seed:02}.csv',index=False)


if __name__=='__main__':
    evaluate(Path(sys.argv[1]),int(sys.argv[2]))
