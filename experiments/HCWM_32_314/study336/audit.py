"""Exact expected gain from history-directed checks over an equal-budget reassignment."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import binom
from .world import L,PRICE,BASE,TRANSFER,NOISE,FLAGS,value

COSTS = (.02,PRICE,.14)


def oracle(rates):
    # Conditional likelihood of a mismatch on a past probe of each type.
    d = NOISE+(1-2*NOISE)*np.array(rates)
    likelihood = binom.pmf(np.arange(L+1)[:,None],L,d[None,:])
    np.testing.assert_allclose(likelihood.sum(0),1.)
    a = likelihood[:,FLAGS[:,0]]
    b = likelihood[:,FLAGS[:,1]]
    joint = .25*a[:,None,:]*b[None,:,:]
    weights = joint.sum(2)
    assert np.isclose(weights.sum(),1.) and (weights>0).all()
    posterior = joint/weights[:,:,None]
    return posterior@value(rates),weights


def audit(out):
    rows = []
    for panel,rates in [('base',BASE),('transfer',TRANSFER),('symmetric',(.2,.2))]:
        gross,p = oracle(rates)
        prior = value(rates).mean(0)
        np.testing.assert_allclose((gross*p[:,:,None]).sum((0,1)),prior)
        np.testing.assert_allclose(value(rates)[1],value(rates)[2,[0,2,1]])
        for cost in COSTS:
            penalty = np.array([0.,cost,cost])
            net = gross-penalty
            action = net.argmax(-1)
            active = (net.max(-1)*p).sum()
            matched = ((prior-penalty)[action]*p).sum()
            if panel=='symmetric':
                assert abs(active-matched)<1.e-12
            rows.append(dict(panel=panel,cost=cost,ideal=active,reassigned=matched,
                             gain=active-matched,best_fixed=(prior-penalty).max(),
                             check=p[action>0].sum(),skip=prior[0]))
    df = pd.DataFrame(rows)
    df.to_csv(out/'audit.csv',index=False)
    gap = df[(df.panel=='base')&(df.cost==PRICE)].gain.item()
    assert gap>.01, 'Stop before learning. Insufficient opportunity for diagnostic checking.'
    np.savetxt(out/'threshold.txt',[gap/2],fmt='%.17g')
    print(f'Ideal gain {100*gap:.6f} points. Half-gain margin {50*gap:.6f}.')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
