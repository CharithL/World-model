"""Only the evaluator sees route availability, schedule and counterfactual actions."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from .design import experience,FEES,COST,STEPS,PANELS,PERIODS,RUNS,WINDOW,BLOCK
from .policy import METHODS,roll


def lag(curve):
    # First pair of successive 32-decision windows beyond the response target.
    # Values refer to the end of the second window. 544 denotes right-censoring.
    hit = np.flatnonzero(curve[1:]&curve[:-1])
    return int((hit[0]+2)*BLOCK) if len(hit) else 512+BLOCK


def evaluate(out,seed):
    d = experience(seed)
    route,action,trust,final = roll(d,seed)
    np.savez_compressed(out/f'state{seed:02}.npz',final=final,cuts=d['cuts'])
    rows,stages,curves,delays = [],[],[],[]
    for p,panel in enumerate(PANELS):
        sl = slice(p*RUNS,(p+1)*RUNS)
        j = route[:,:,sl]
        a = action[:,:,sl]
        working = d['live'][:,None,sl]
        check = j>0
        paid = FEES[a]+COST*check
        token = d['pay'][np.arange(STEPS)[:,None,None],np.arange(RUNS),a]
        net = token-paid
        useful = check&(j==working)
        wasted = check&(j!=working)
        assert np.array_equal(useful|wasted,check)
        if panel=='null':
            assert not useful.any()
        metrics = dict(net=net,gross=token,check=check,useful=useful,wasted=wasted,
                       port_a=j==1,port_b=j==2,backup=(a==1)|(a==2),accept=a==3)
        score = trust[:,sl,:]
        for name,v in metrics.items():
            assert np.isfinite(v).all(),name
        for m,method in enumerate(METHODS):
            row = dict(seed=seed,panel=panel,method=method)
            rows.append(dict(**row,**{k:v[:,m].mean() for k,v in metrics.items()}))
        # Same transcript, no authority over testing. Every readout was asserted.
        rows.append(rows[-len(METHODS)] | {'method':'passive'})
        for s,period in enumerate(PERIODS):
            inside = d['period']==s
            for part,mask in [('all',inside),('early',inside&(d['age']<BLOCK)),
                              ('late',inside&(d['left']<=WINDOW))]:
                for m in range(len(METHODS)):
                    values = {k:v[:,m][mask].mean() for k,v in metrics.items()}
                    stages.append(dict(seed=seed,panel=panel,period=period,part=part,
                                       method=METHODS[m],**values))
            if panel!='matched':
                continue
            # Exact event time. Average over replicas with the same number of
            # decisions since each change. No bins overlap a subsequent change.
            t = np.argmax(inside,axis=0)[None,:]+np.arange(512)[:,None]
            col = np.arange(RUNS)
            block = {}
            for key,v in dict(net=net[:,0],check=check[:,0],port_a=j[:,0]==1,port_b=j[:,0]==2,
                              trust_a=score[:,:,0],trust_b=score[:,:,1]).items():
                block[key] = v[t,col].reshape(-1,BLOCK,RUNS).mean((1,2),dtype=float)
            for b in range(len(block['net'])):
                curves.append(dict(seed=seed,period=period,end=(b+1)*BLOCK,
                                   **{k:v[b] for k,v in block.items()}))
            success = (block['check']<.30 if s==2 else
                       block['port_b']>.50 if s==1 else block['port_a']>.50)
            n = lag(success)
            delays.append(dict(seed=seed,period=period,bin_end=n,censored=int(n>512)))
    for key,items in [('arms',rows),('stages',stages),('curve',curves),('delay',delays)]:
        pd.DataFrame(items).to_csv(
            out/f'{key}{seed:02}.csv',index=False)


if __name__=='__main__':
    evaluate(Path(sys.argv[1]),int(sys.argv[2]))
