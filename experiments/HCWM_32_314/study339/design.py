"""A paired crossing of inactive test type and temporary alternate availability."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from study337.learn import FEE
from study338.design import BASELINE,MASS,COST,RUNS,STEPS,SEEDS,experience

CELLS = ('sham_alternate','repeat_alone','sham_alone','repeat_alternate')
SLOTS = (0,1,3,4)  # slot 2 in the locked 3.38 code is reserved for its safe action
N = RUNS*len(CELLS)


def worlds(seed):
    # Fresh schedules and fresh potential outcomes from the unmodified generator.
    d = experience(seed+100000)
    assert np.array_equal(d['packet'][:,:RUNS],d['packet'][:,2*RUNS:3*RUNS])
    pkt = d['packet'].reshape(STEPS,5,RUNS,2)
    valid = d['live'].reshape(STEPS,5,RUNS)
    # Slots 0 and 1 preserve the two original 3.38 settings. Copy A from the
    # appropriate setting and splice only the alternate B when scheduled.
    b_on = d['period']==1
    sham_b = pkt[:,4,:,1].copy()
    live_b = pkt[:,0,:,1].copy()
    pkt[:,3] = pkt[:,0]
    pkt[:,3,:,1] = sham_b
    valid[:,3] = valid[:,1]
    pkt[:,4] = pkt[:,1]
    pkt[:,4,:,1] = np.where(b_on,live_b,pkt[:,1,:,1])
    valid[:,4] = valid[:,0]
    for x,y in ((0,3),(4,1)):
        assert np.array_equal(pkt[:,x,:,0],pkt[:,y,:,0])
        assert np.array_equal(pkt[:,x,:,1][~b_on],pkt[:,y,:,1][~b_on])
        assert np.array_equal(valid[:,x]==1,valid[:,y]==1)
        assert np.array_equal(valid[:,x]==2,b_on) and not (valid[:,y]==2).any()
    assert np.array_equal(pkt[:,0,:,1][b_on],pkt[:,4,:,1][b_on])
    assert np.array_equal(valid[:,0],valid[:,4]) and np.array_equal(valid[:,1],valid[:,3])
    assert np.shares_memory(d['packet'],pkt) and np.shares_memory(d['live'],valid)
    return d


def hypotheses(model):
    # Hypothesis order is live memory test, independent sham, ordinary repeat.
    before,prob,post = model
    likelihood = prob[:,:1,:]
    k_law = np.concatenate([likelihood,likelihood,prob[:,1:2,:]],axis=1)
    skip = np.broadcast_to(before[:,None,None,:],post[:,:1].shape)
    reward = np.concatenate([post[:,:1],skip,post[:,1:2]],axis=1)
    return before,k_law,reward


def opportunity(out):
    before,p,y = hypotheses(BASELINE)
    np.testing.assert_allclose(p.sum(-1),1.)
    np.testing.assert_array_equal(p[:,0],p[:,1])
    for mode in range(3):
        np.testing.assert_allclose((p[:,mode,:,None]*y[:,mode]).sum(1),before)
    start = (before-FEE).max(1)
    joint = p[:,:,:,None]*(y-FEE)
    # Best action after every possible packet. The joint includes its mass.
    def value(rate,broken):
        raw = rate*joint[:,0]+(1-rate)*joint[:,broken]
        return raw.max(-1).sum(1)-COST
    live = MASS@np.maximum(start,value(1.,1))
    skip = MASS@start
    rows = []
    for cell in CELLS:
        broken = 1 if cell.startswith('sham') else 2
        b = .25 if cell.endswith('alternate') else 0.
        inactive = np.maximum(start,value(0.,broken))
        np.testing.assert_allclose(inactive,start,atol=1.e-12)
        informed = (.5+b)*live+(.5-b)*(MASS@inactive)
        fixed = MASS@np.maximum.reduce([start,value(.5,broken),value(b,broken)])
        assert informed>fixed>=skip-1.e-12
        rows.append(dict(cell=cell,no_test=skip,always_available=live,static=fixed,
                         informed=informed,gap=informed-fixed))
    df = pd.DataFrame(rows)
    df.to_csv(out/'opportunity.csv',index=False)
    gap = df.set_index('cell').loc['repeat_alone','gap']
    assert gap>.002, 'Stop before evaluation. Too little value in route information.'
    np.savetxt(out/'threshold.txt',[gap/2],fmt='%.17g')
    print(f'Original rerouting opportunity {100*gap:.6f} points. Margin {50*gap:.6f}.')


if __name__=='__main__':
    opportunity(Path(sys.argv[1]))
