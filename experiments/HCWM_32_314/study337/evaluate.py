"""Apply frozen strategies to common draws. Expose no flags to inference."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from .world import H,P,index,sample,COST,N,REPAIR
from .learn import fit,plan,beliefs,FEE
from .audit import ideal,PANELS,COSTS


def scores(tokens,probe,repair,cost):
    gross = tokens[np.arange(len(repair)),repair]
    net = gross-cost*(probe>0)-REPAIR*(repair>0)
    arrays = dict(net=net,gross=gross,check=probe>0,internal=probe==1,standard=probe==2,
                  protect=repair==1,replace=repair==2,skip_repair=repair==0)
    result = {k:v.mean() for k,v in arrays.items()}
    parts = [{k:v[j::4].mean() for k,v in arrays.items()} for j in range(4)]
    e,m = parts[1:3]
    result['selectivity'] = .5*(m['protect']-e['protect']+e['replace']-m['replace'])
    result['targeted'] = .5*(m['protect']+e['replace'])
    result['single'] = .5*(m['net']+e['net'])
    return result,parts


def evaluate(out,seed):
    params,models = fit(seed)
    best = params["selected"]
    post = beliefs(params["priors"][best],params["emissions"][best],params["reward"])[2]
    np.savez_compressed(out/f'model{seed:02}.npz',**params)
    rows,cells = [],[]
    for t,(panel,rates,alias) in enumerate(PANELS):
        rng = np.random.default_rng(5530000+100*t+seed)
        h,p,y = sample(rng,rates,True,alias)
        permutation = rng.permutation(len(h))
        models['ideal'] = ideal(rates,alias)[0]
        for cost in COSTS:
            def add(name,probe,repair):
                avg,groups = scores(y,probe,repair,cost)
                if alias and name!='reassigned':
                    assert np.array_equal(repair[1::4],repair[2::4])
                    assert avg['selectivity']==0.
                meta = dict(seed=seed,panel=panel,cost=cost,method=name)
                rows.append(dict(**meta,**avg))
                if cost==COST:
                    for mode,group in enumerate(groups):
                        cells.append(dict(**meta,storage=mode//2,sensor=mode%2,**group))
            for name,model in models.items():
                first,stop,repair,q = plan(model,cost)
                x = index(h,H,name=='tally')
                k = np.stack([index(p[:,j],P,name=='tally') for j in range(2)],axis=1)
                probe = first[x]
                def act(choice):
                    j = np.maximum(choice-1,0)
                    observation = k[np.arange(len(x)),j]
                    return np.where(choice==0,stop[x],repair[x,j,observation])
                a = act(probe)
                add(name,probe,a)
                if name!='active':
                    continue
                # A passive copy can implement the same readout given the actual packet.
                replay = stop[x].copy()
                for j in range(2):
                    mask = probe==j+1
                    replay[mask] = repair[x[mask],j,k[mask,j]]
                assert np.array_equal(a,replay)
                add('replay',probe,replay)
                add('no_probe',np.zeros_like(probe),stop[x])
                normal = 2*(q[x,2]>q[x,0]).astype(int)
                add('ordinary_only',normal,act(normal))
                forced = np.ones_like(probe)
                add('always_internal',forced,act(forced))
                # Move the requested test but use the recipient's own response.
                assigned = probe[permutation]
                add('reassigned',assigned,act(assigned))
                # Exchange inferred component weights after testing. The passive histories
                # and probe choices match within every single-high pair. Reapply readout.
                assert np.array_equal(probe[1::4],probe[2::4])
                j = np.maximum(probe-1,0)
                z = post[x,j,k[np.arange(len(x)),j]]
                donor = z.reshape(N,4,4)[:,[0,2,1,3]].reshape(-1,4)
                revised = (donor@params["reward"]-FEE).argmax(1)
                swapped = np.where(probe==0,stop[x],revised)
                np.testing.assert_array_equal(swapped,a.reshape(N,4)[:,[0,2,1,3]].ravel())
                add("swap_state",probe,swapped)
    pd.DataFrame(rows).to_csv(out/f'arms{seed:02}.csv',index=False)
    pd.DataFrame(cells).to_csv(out/f'cells{seed:02}.csv',index=False)


if __name__=='__main__':
    evaluate(Path(sys.argv[1]),int(sys.argv[2]))
