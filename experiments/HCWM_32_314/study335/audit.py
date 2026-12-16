"""Exact expected payoff for the five joint choices, before learning."""
from pathlib import Path
from itertools import product
import sys
import numpy as np
import pandas as pd
from study333.world import STATE
from study333.reference import pr,law
from study334.audit import value
from .world import PANELS,COSTS,PRIMARY,BASE,WINDOW,HAZARD,M


def conditional(q):
    # P(history, optional result, final body | sensor sign) for each possible local action.
    h,n = BASE
    a = np.zeros((2,16,5,2))
    r,s,early,late = STATE.T
    for p,b,f,anchor,d in product(range(2),repeat=5):
        w = .5*pr(f,0,h)*pr(anchor,p,n)*pr(d,0,q)
        w = w*pr(r,anchor^d,M)*pr(s,anchor^d,M)*pr(early,p^b^f,n)*pr(late,p^b,n)
        a[p,:,0,b] += w
        for z,y in product(range(2),repeat=2):
            a[p,:,1+2*z+y,b] += w*pr(y,p^(z*b),n)
    base = law(h,M,n)
    np.testing.assert_allclose(a.mean(0),(1-q)*base+q*base[np.arange(16)^3],atol=1.e-14)
    np.testing.assert_allclose(a[:,:,0].sum((1,2)),1.)
    return a


def feature_law(bias,q,history):
    # Joint distribution of the current sensor and an observed label or trailing count.
    sensor = np.array([[bias,1-bias],[1-bias,bias]])
    if not history:
        return .5*sensor
    # The previous seven records each contribute one noisy first copy.
    err = (1-(1-2*BASE[1])*(1-2*M)*(1-2*q))*.5
    emission = sensor@np.array([[1-err,err],[err,1-err]])
    transition = np.array([[1-HAZARD,HAZARD],[HAZARD,1-HAZARD]])
    count = np.zeros((WINDOW+1,2))
    count[0] = .5
    for _ in range(WINDOW):
        nxt = count*emission[:,0]
        nxt[1:] += count[:-1]*emission[:,1]
        count = nxt@transition
    return count@sensor


def audit(out):
    rows,weights = [],{}
    for panel,(bias,q) in PANELS.items():
        cond = conditional(q)
        for kind in ('label','history'):
            feature = feature_law(bias,q,kind=='history')
            np.testing.assert_allclose(feature.sum(0),[.5,.5],atol=1.e-13)
            weights[panel+'_'+kind] = feature
            # Half exchange uses an independent same-law trajectory as a donor.
            independent = np.outer(feature.sum(1),[.5,.5])
            def join(w):
                return np.einsum('zp,pikb->zikb',w,cond).reshape(-1,5,2)
            informed,shuffled = join(feature),join(independent)
            for price in COSTS:
                a,s,b = [value(l,price) for l in (informed,shuffled,cond.mean(0))]
                gain = a['net']-s['net']
                assert abs(s['net']-b['net'])<1.e-12 and gain>=-1.e-12
                if panel=='symmetric':
                    assert abs(gain)<1.e-12
                rows.append(dict(panel=panel,kind=kind,price=price,ideal=a['net'],shuffled=s['net'],
                    blind=b['net'],gain=gain,skip=a['skip'],skip_gain=a['skip']-s['skip'],
                    check=a['check'],shuffled_check=s['check']))
    np.savez(out/'feature_laws.npz',**weights)
    df = pd.DataFrame(rows)
    df.to_csv(out/'audit.csv',index=False)
    primary = df[(df.panel=='base')&(df.price==PRIMARY)].set_index('kind')
    gap = primary.loc['label','gain']
    assert gap>.0001, 'Stop. Insufficient decision value for the primary comparison.'
    np.savetxt(out/'threshold.txt',[gap/2],fmt='%.17g')
    print(f'Ideal label gain {100*gap:.6f} points. Primary threshold {50*gap:.6f}.')
    print("Ideal history gain %.6f points." % (100*primary.loc['history','gain']))


if __name__=='__main__':
    audit(Path(sys.argv[1]))
