"""Exact expected value of cue access under the actual two-axis joint check budget."""
from itertools import product
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from study333.world import PROBES, STATE, ETA
from study333.reference import law as independent
from .model import Q,M,TESTS,COSTS,PRIMARY,REGIMES,BAL


def mass(rates,law):
    h,n = rates
    # Joint mass of visible bits, optional reading, and current actuator direction.
    ref = independent(h,M,n)
    out = np.empty((32,5,2))
    for c in (0,1):
        a,b = law if c else (1-law[0],1-law[1])
        out[16*c:16*c+16] = Q*a*ref[np.arange(16)^3]+(1-Q)*b*ref
    # Independent enumeration over raw initial sensor reading and memory errors.
    check = np.zeros_like(out)
    r,s,u,v = STATE.T
    def match(x,y,p):
        return np.where(x==y,1-p,p)
    for p,b,f,anchor,d,c in product(range(2),repeat=6):
        w = .25*match(f,0,h)*match(anchor,p,n)*match(d,0,Q)*match(c,0,law[1-d])
        w = w*match(r,anchor^d,M)*match(s,anchor^d,M)*match(u,p^b^f,n)*match(v,p^b,n)
        sl = slice(16*c,16*c+16)
        check[sl,0,b] += w
        for z,y in product(range(2),repeat=2):
            check[sl,1+2*z+y,b] += w*match(y,p^(z*b),n)
    np.testing.assert_allclose(check,out,rtol=1.e-12,atol=1.e-15)
    return out


def value(L,cost):
    # A goal sign relabels the two terminal motor choices without changing the maximum.
    marg = L.sum(2)
    px = marg[:,0]
    assert (px>0).all() and np.isclose(px.sum(),1)
    for z in range(2):
        np.testing.assert_allclose(marg[:,1+2*z:3+2*z].sum(1),px)
    best = ETA*marg+(1-2*ETA)*L.max(2)
    options = np.stack([best[:,0],best[:,1:3].sum(1),best[:,3:].sum(1)],axis=1)/px[:,None]
    # Enumerate the 32 x 32 histories and all five joint actions. Cost is paid just once.
    scores = []
    for a,(i,j) in enumerate(PROBES):
        left = options[:,1+i if a else 0]
        right = options[:,1+j if a else 0]
        scores.append(.5*(left[:,None]+right[None,:])-(cost if a else 0))
    scores = np.stack(scores,axis=2)
    weight = np.outer(px,px)
    return dict(net=(weight*scores.max(2)).sum(),skip=(weight*scores[:,:,0]).sum(),
                check=(weight*(scores.argmax(2)>0)).sum())


def audit(out):
    lines,save = [],{}
    for panel,rates in TESTS.items():
        for name,law in {**REGIMES,**{'balanced_'+k:v for k,v in BAL.items()}}.items():
            L = mass(rates,law)
            freq = Q*law[0]+(1-Q)*law[1]
            # A donor from a different independent trial has this same cue frequency,
            # independently of the recipient's two histories, draws, and latent states.
            S = mass(rates,(freq,freq))
            blind = L[:16]+L[16:]
            np.testing.assert_allclose(S[:16]+S[16:],blind)
            save[panel+'_'+name] = L
            if name.startswith('balanced'):
                assert abs(freq-.5)<1.e-12
            for price in COSTS:
                a,s,b = [value(l,price) for l in (L,S,blind)]
                assert abs(s['net']-b['net'])<1.e-12
                assert abs(s['skip']-a['skip'])<1.e-12
                gain = a['net']-s['net']
                assert gain>=-1.e-12
                if name.endswith('useless'):
                    assert abs(gain)<1.e-12
                lines.append(dict(panel=panel,regime=name,price=price,frequency=freq,
                                  ideal=a['net'],shuffled=s['net'],blind=b['net'],gain=gain,
                                  skip=a['skip'],skip_gain=a['skip']-s['skip'],
                                  checks=a['check'],shuffled_checks=s['check']))
    df = pd.DataFrame(lines)
    df.to_csv(out/'audit.csv',index=False)
    np.savez(out/'likelihoods.npz',**save)
    row = df[(df.panel=='base')&(df.regime=='valid')&(df.price==PRIMARY)]
    assert len(row)==1
    gap = row.gain.item()
    assert gap>.0001, 'STOP: insufficient feasible gain'
    np.savetxt(out/'threshold.txt',[gap/2],fmt='%.17g')
    print(f'Ideal gain {100*gap:.6f} points. Primary margin {50*gap:.6f} points.')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
