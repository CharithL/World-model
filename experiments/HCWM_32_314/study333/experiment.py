"""Paired evaluation with fresh sensor, motor and memory disturbances."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from .world import TRIALS,GOALS,PROBES,BLOCKS,COSTS,draw,World,state,encode
from .reference import Reference,audit
from .learner import train,tables,plan,decide,probability


def shortcut(sense):
    r,s,u,v = sense.history.transpose(2,0,1)
    # If two copies of the drift reading disagree, remeasure drift.
    # Otherwise repeat a disputed motor measurement. Simultaneous doubts favor drift.
    motor = (r==s)&(u!=v)
    return np.where(((r!=s)|(u!=v)).any(1),encode(motor[:,0],motor[:,1]),0)


def recent(sense,k):
    r,_,_,m = sense.history.transpose(2,0,1)
    r = np.where((k>0)&(k<3),k-1,r)
    m = np.where(k>=3,k-3,m)
    return r^m^sense.goal


def grade(w,act,u,conf,prior,basecmd,baseconf,cost):
    reward = w.reward(u)
    base_reward = w.reward(basecmd)
    motor = PROBES[act]
    rest = (act!=0)[:,None]&(motor==0)
    pulse = motor>0
    gross = reward.mean()
    d = dict(n=len(act),reward=gross,net=gross-cost*(act>0).mean(),check=(act>0).mean(),
             correct=((w.body^u)==w.sense.goal).mean(),rest=rest.mean(),move=pulse.mean(),
             changed=(basecmd!=u).mean(),before=base_reward.mean(),rescued=((reward==1)&(base_reward==0)).mean(),
             harmed=((reward==0)&(base_reward==1)).mean())
    if conf is not None:
        d.update(brier=((conf-reward)**2).mean(),forecast=conf.mean(),
                 prior_brier=((baseconf-base_reward)**2).mean(),prior_forecast=baseconf.mean(),
                 constant_brier=((prior-base_reward)**2).mean())
    for a in range(5):
        d['action'+str(a)] = (act==a).mean()
    return d


def test(seed,out):
    model,observer = train(seed,out)
    est,p,q = tables(model['payoff'],model['feedback'])
    passive = tables(observer['payoff'],observer['feedback'])[0]
    direct = probability(model['direct'])
    oracle = Reference(out)
    rng = np.random.default_rng(5150000+seed)
    draws = draw(rng,TRIALS)
    goals = np.tile(GOALS,(TRIALS//4,1))
    ix = np.arange(TRIALS)
    # Derangements within exact goal and rate strata, independent of observations.
    perm,perm2 = [(ix+4*k)%TRIALS for k in rng.choice(np.arange(1,TRIALS//4),2,replace=False)]
    random_kind = rng.integers(1,5,size=TRIALS)
    assert np.array_equal(goals[perm],goals) and not (perm==ix).any()
    # Fixed reliability guess estimated from the entire training distribution of skip choices.
    n,k = model['payoff'][:,:,0]
    choose = est[:,0].argmax(-1)
    ii = np.indices(choose.shape)
    ids = (ii[0],ii[1],choose)
    prior = k[ids].sum()/n[ids].sum()
    zero = np.zeros(TRIALS,int)
    omit = np.zeros_like(goals)
    rows,matched = [],[]
    store = {}
    for block,rates in enumerate(BLOCKS):
        h,m,n = rates
        w = World(draws,rates,goals)
        sense = w.sense
        x,g = state(sense),sense.goal
        initial,pre = decide(est,x,g,omit)
        for cost in COSTS:
            active = plan(q,x,g,cost)
            share = w.sample(active)
            controls = dict(active=active,yoked=active[perm],
                            random=np.where(active[perm2]>0,random_kind,0),
                            passive=active.copy(),copy=active.copy(),skip=zero,
                            always_rest=zero+1,always_move=zero+4,
                            direct=plan(direct,x,g,cost),conflict=shortcut(sense),
                            recent=shortcut(sense),ideal=oracle.choose(x,cost))
            assert np.array_equal(np.bincount(controls['yoked'],minlength=5),
                                  np.bincount(active,minlength=5))
            assert np.sum(controls['random']>0)==np.sum(active>0)
            for label,a in controls.items():
                # Exact passive and copy see the active observations without selecting them.
                key = share.copy() if label in ('passive','copy') else w.sample(a)
                if label=='ideal':
                    u,conf = oracle.decide(x,g,key)
                    basecmd,baseconf = oracle.decide(x,g,omit)
                elif label=='recent':
                    u,conf = recent(sense,key),None
                    basecmd,baseconf = recent(sense,omit),None
                elif label=='passive':
                    u,conf = decide(passive,x,g,key)
                    basecmd,baseconf = decide(passive,x,g,omit)
                else:
                    u,conf = decide(est,x,g,key)
                    basecmd,baseconf = initial,pre
                if label=='active':
                    active_choice = u.copy()
                if label=='copy':
                    assert np.array_equal(u,active_choice) and np.array_equal(key,share)
                row = grade(w,a,u,conf,prior,basecmd,baseconf,cost)
                rows.append(dict(seed=seed,block=block,body=h,memory=m,sensor=n,cost=cost,
                                 method=label,**row))
            # Memory-only comparisons. All motor readings, latent dynamics and noises match.
            if m==0:
                store[h,n,cost] = (x,active,initial,pre,w.reward(initial))
            else:
                old,a0,u0,c0,r0 = store[h,n,cost]
                assert np.array_equal(x//4,old//4)
                same = (x==old).all(1)
                assert np.array_equal(active[same],a0[same])
                assert np.array_equal(pre[same],c0[same])
                # On axes with two flipped copies, no disagreement flag is visible.
                for label,mask in [('both',w.damage.all(2)),('one',w.damage.sum(2)==1),
                                   ('neither',~w.damage.any(2))]:
                    assert mask.any()
                    inspect = lambda a: ((a!=0)[:,None] & (PROBES[a]==0))
                    matched.append(dict(seed=seed,body=h,sensor=n,cost=cost,flips=label,
                        count=mask.sum(),rest_change=inspect(active)[mask].mean()-inspect(a0)[mask].mean(),
                        predicted_error_change=(c0-pre)[mask].mean(),
                        error_change=(r0-w.reward(initial))[mask].mean(),
                        same_command=(initial==u0)[mask].mean(),identical_visible=same.mean()))
    df = pd.DataFrame(rows)
    assert len(df)==8*2*12 and np.isfinite(df.net).all()
    df.to_csv(out/f'arm{seed:02}.csv',index=False)
    pd.DataFrame(matched).to_csv(out/f'fault{seed:02}.csv',index=False)


if __name__=='__main__':
    folder = Path(sys.argv[1])
    if sys.argv[2]=='audit':
        audit(folder)
    else:
        test(int(sys.argv[2]),folder)
