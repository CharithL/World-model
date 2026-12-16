"""Summaries use evaluator-only phase boundaries. Raw streams regenerate from seed."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from study338.design import BLOCK,WINDOW
from study338.evaluate import lag
from .design import CELLS,SLOTS,STEPS,RUNS,COST,FEE,worlds
from .agents import METHODS,evaluate_policies


def evaluate(out,seed):
    d = worlds(seed)
    route,action,trace,state,old_state = evaluate_policies(d,seed)
    np.savez_compressed(out/f'state{seed:02}.npz',three=state,locked=old_state,cuts=d['cuts'])
    scores,parts,beliefs,curves,delays = [],[],[],[],[]
    phase = d['period']
    idx = np.arange(RUNS)
    t = np.arange(STEPS)[:,None]
    fail_at = d['cuts'][:,0]
    back_at = d['cuts'][:,2]
    fault = (t>=fail_at)&(t<back_at)
    assert np.array_equal(fault,(phase==1)|(phase==2))
    masks = dict(start=phase==0,failed=fault,restored=phase==3,alternate=phase==1,
                 no_alternate=phase==2,fail_late=fault&(t>=back_at-WINDOW),
                 restore_early=(phase==3)&(t<back_at+WINDOW),
                 restore_late=(phase==3)&(d['left']<=WINDOW))
    for cell_i,cell in enumerate(CELLS):
        s = slice(cell_i*RUNS,(cell_i+1)*RUNS)
        active = d['live'][:,SLOTS[cell_i]*RUNS:(SLOTS[cell_i]+1)*RUNS]
        j = route[:,:,s]
        a = action[:,:,s]
        y = d['pay'][np.arange(STEPS)[:,None,None],idx,a]
        buy = j>0
        net = y-(COST*buy+FEE[a])
        variables = dict(net=net,check=buy,port_a=j==1,port_b=j==2,live=buy&(j==active[:,None,:]),
                         backup=a>0,gross=y)
        for m,method in enumerate(METHODS):
            meta = dict(seed=seed,cell=cell,method=method)
            scores.append(dict(**meta,**{k:v[:,m].mean() for k,v in variables.items()}))
            for name,mask in masks.items():
                parts.append(dict(**meta,part=name,share=mask.mean(),net=net[:,m][mask].mean(),
                                  check=buy[:,m][mask].mean(),port_a=variables['port_a'][:,m][mask].mean(),
                                  port_b=variables['port_b'][:,m][mask].mean()))
        scores.append(scores[-len(METHODS)] | {'method':'passive'})
        # Pre-choice state, including every skip. Always decode the same port A.
        w = trace[:,s,0,:]
        label = 2 if cell.startswith('repeat') else 1
        for name,mask in masks.items():
            sub = w[mask]
            true = label if name in ('failed','fail_late','alternate','no_alternate') else 0
            prob = sub.mean(0,dtype=float)
            beliefs.append(dict(seed=seed,cell=cell,part=name,live_weight=prob[0],
                                sham_weight=prob[1],repeat_weight=prob[2],
                                correct=(sub.argmax(-1)==true).mean()))
        for event,boundary in [('failure',fail_at),('restoration',back_at)]:
            tx = boundary[None,:]+np.arange(512)[:,None]
            def by_bin(v):
                return v[tx,idx].reshape(-1,BLOCK,RUNS).mean((1,2),dtype=float)
            use = by_bin(j[:,0]==1)
            locked = by_bin(j[:,METHODS.index('two')]==1)
            if cell=='repeat_alone':
                for method,q in [('three',use),('two',locked)]:
                    end = lag(q<.30 if event=='failure' else q>.50)
                    delays.append(dict(seed=seed,event=event,method=method,bin_end=end,
                                       censored=int(end>512)))
            if cell.endswith('alone'):
                live,sham,repeat = [by_bin(w[:,:,b]) for b in range(3)]
                for b in range(len(use)):
                    curves.append(dict(seed=seed,cell=cell,event=event,end=(b+1)*BLOCK,
                                       three=use[b],two=locked[b],live=live[b],
                                       sham=sham[b],repeat=repeat[b]))
    for name,data in [('scores',scores),('parts',parts),('beliefs',beliefs),
                      ('curves',curves),('delays',delays)]:
        pd.DataFrame(data).to_csv(out/f'{name}{seed:02}.csv',index=False)


if __name__=='__main__':
    evaluate(Path(sys.argv[1]),int(sys.argv[2]))
