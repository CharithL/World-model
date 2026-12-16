"""Full finite sum over packet observations using the known physical distribution."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from .world import generative,BASE,TRANSFER,COST
from .learn import beliefs,plan

PANELS = [('base',BASE,False),('transfer',TRANSFER,False),('alias',BASE,True)]
COSTS = (0.,COST,.12)


def ideal(rates,alias):
    return beliefs(np.full(4,.25),*generative(rates,alias))[:2]


def audit(out):
    rows = []
    for panel,rates,alias in PANELS:
        model,mass = ideal(rates,alias)
        before,prob,after = model
        np.testing.assert_allclose(mass.sum(),1.)
        for j in range(2):
            np.testing.assert_allclose((prob[:,j,:,None]*after[:,j]).sum(1),before)
        np.testing.assert_allclose(before[:,1],before[:,2])
        for cost in COSTS:
            chosen,_,_,q = plan(model,cost)
            if alias:
                np.testing.assert_allclose(q[:,1],q[:,2])
                np.testing.assert_allclose(after[:,:,:,1],after[:,:,:,2])
            net = mass@q.max(1)
            fallback = mass@q[:,0]
            normal = mass@q[:,[0,2]].max(1)
            rows.append(dict(panel=panel,cost=cost,net=net,no_probe=fallback,
                             normal_only=normal,gain=net-fallback,route_gain=net-normal,
                             internal=mass[chosen==1].sum(),standard=mass[chosen==2].sum()))
    d = pd.DataFrame(rows)
    d.to_csv(out/'audit.csv',index=False)
    g = d[(d.panel=='base')&(d.cost==COST)].route_gain.item()
    assert g>.01, 'Stop. Independent route has too little potential value.'
    np.savetxt(out/'threshold.txt',[g/2],fmt='%.17g')
    print(f'Ideal route gain {100*g:.6f} points. Half-gain threshold {50*g:.6f}.')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
