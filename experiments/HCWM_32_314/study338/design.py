"""Exact one-trial opportunities and long, unannounced changes in diagnostic validity."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from study337.world import H,P,BASE,COST,NOISE,FEEDBACK,MODES,SEEDS,generative,likelihood
from study337.learn import beliefs,FEE

RUNS = 64
STEPS = 3072
WINDOW = 192
BLOCK = 32
PANELS = ('matched','original','transfer','stationary','null')
PERIODS = ('start','alternative','outage','restored')
SAFE = .72
FEES = np.r_[FEE,0.]
TRUE = beliefs(np.full(4,.25),*generative(BASE,False))
BASELINE, MASS, _ = TRUE


def exact(offer):
    before,dist,post = BASELINE
    p = dist[:,0]
    q = post[:,0]
    baseline = (before-FEE).max(1)
    if offer:
        baseline = np.maximum(baseline,SAFE)
    def gain(w):
        # Packet likelihood is identical under useful and matched sham routes.
        best = (w*q+(1-w)*before[:,None,:]-FEE).max(2)
        if offer:
            best = np.maximum(best,SAFE)
        return ((best*p).sum(1)-COST-baseline).clip(min=0)
    off = MASS@baseline
    useful = MASS@gain(1.)
    static = MASS@np.maximum(gain(.5),gain(.25))
    assert np.max(gain(0.))<1.e-12
    assert np.all(gain(.5)>=gain(.25)-1.e-12)
    return dict(task='safe_option' if offer else 'steering',no_check=off,live=off+useful,
                informed=off+.75*useful,static=off+static,opportunity=.75*useful-static)


def audit(out):
    model,mass,_ = TRUE
    before,dist,post = model
    np.testing.assert_allclose(mass.sum(),1.)
    # Reconstruct the useful packet law from the environment. Matched sham
    # packets draw an independent sample from this conditional distribution.
    em,reward = generative(BASE,False)
    h,k = likelihood(H,em[:,0]),likelihood(P,em[:,1])
    joint = h.T@k/4
    np.testing.assert_allclose(joint,mass[:,None]*dist[:,0])
    np.testing.assert_allclose((dist[:,0,:,None]*post[:,0]).sum(1),before)
    np.testing.assert_allclose(mass@before,reward.mean(0))
    rows = pd.DataFrame([exact(False),exact(True)])
    rows.to_csv(out/'opportunity.csv',index=False)
    gap = rows.opportunity.iloc[0]
    assert gap>.01 and rows.opportunity.iloc[1]>0
    np.savetxt(out/'threshold.txt',[gap/2],fmt='%.17g')
    print(f'Ideal timing opportunity {100*gap:.6f} points. Half-gap {50*gap:.6f}.')


def schedules(seed):
    # Same boundary distribution for all panels, including stationary controls.
    rng = np.random.default_rng(5610000+seed)
    cuts = np.array([768,1536,2304])+rng.integers(-120,121,(RUNS,3))
    order = np.tile([0,1,2,3],(RUNS,1))
    order[1::2] = [0,2,1,3]
    t = np.arange(STEPS)[:,None]
    phase = (t[:,:,None]>=cuts).sum(2)
    start = np.column_stack([np.zeros(RUNS,int),cuts])
    end = np.column_stack([cuts,np.full(RUNS,STEPS)])
    ix = np.arange(RUNS)
    period = order[ix,phase]
    age = t-start[ix,phase]
    left = end[ix,phase]-t
    assert (end-start).min()>=512
    return period,age,left,cuts


def packet(rng,rate,n):
    return (rng.binomial(n,rate)*(n+1)+rng.binomial(n,1-rate)).astype(np.int16)


def experience(seed):
    rng = np.random.default_rng(5620000+seed)
    period,age,left,cuts = schedules(seed)
    shape = (STEPS,RUNS)
    flags = rng.integers(4,size=shape)
    m,e = np.array(BASE)[MODES[flags]].transpose(2,0,1)
    combined = m+e-2*m*e
    h = packet(rng,combined,H)
    live = np.array([1,2,0,1])[period]
    availability = np.stack([live,np.where(live==1,1,0),live,np.ones_like(live),
                             np.zeros_like(live)],axis=1).reshape(STEPS,-1)
    # The play order is independent of the identity of the current fault.
    # Each panel uses common physical draws. A policy can see at most one packet.
    cdf = BASELINE[1][:,0].cumsum(1)
    answers = []
    for j in (1,2):
        valid = packet(rng,m,P)
        ordinary = packet(rng,combined,P)
        fake = (rng.random(shape)[:,:,None]>cdf[h]).sum(2)
        assert fake.max()<25
        damaged = np.stack([fake,ordinary,fake,fake,fake],axis=1).reshape(STEPS,-1)
        answers.append(np.where(availability==j,np.tile(valid,(1,len(PANELS))),damaged))
    # XOR reduction of the 3.37 command law. Compare with the physical command.
    s,b,g = [rng.random(shape)<.5 for _ in range(3)]
    mem,external,backup = rng.random(shape)<m,rng.random(shape)<e,rng.random(shape)<NOISE
    bad = np.stack([mem^external,backup^external,mem^backup],axis=2)
    cmd = (bad^s[:,:,None]^(s^b)[:,:,None]^g[:,:,None]).astype(int)
    hit = (1+(1-2*b.astype(int)[:,:,None])*(2-4*cmd)<0)==g[:,:,None]
    assert np.array_equal(hit,~bad)
    token = (hit^(rng.random(shape)[:,:,None]<FEEDBACK)).astype(float)
    pay = np.concatenate([token,np.full((*shape,1),SAFE)],axis=2)
    return dict(period=period,age=age,left=left,cuts=cuts,live=availability,h=h,
                packet=np.stack(answers,axis=2),pay=pay,flags=flags,explore=rng.random(shape),
                random_port=rng.integers(2,size=shape),tie=rng.integers(2,size=shape))


if __name__=='__main__':
    audit(Path(sys.argv[1]))
