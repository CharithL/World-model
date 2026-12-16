"""Frozen choices on common trials. All latent-stratum labels are evaluator-only."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from study333.world import PROBES,draw,GOALS
from study333.experiment import shortcut
from study333.learner import plan,decide,tables
from .model import fit,Episode,REGIMES,BAL,TESTS,PRIMARY,COSTS,N,BATCH,parameters,add


def rest(a):
    return (a[:,None]>0)&(PROBES[a]==0)


def act(e,model,code,price,forced=None):
    est,_,q = model
    goals = e.g
    initial,prior = decide(est,code,goals,np.zeros_like(goals))
    a = plan(q,code,goals,price) if forced is None else forced
    key = e.plant.sample(a)
    final,confidence = decide(est,code,goals,key)
    # All forecasts precede payoff. Neither payoff is used by any policy.
    before = e.plant.reward(initial)
    after = e.plant.reward(final)
    return dict(action=a,initial=initial,final=final,prior=prior,confidence=confidence,
                before=before,after=after,rest=rest(a))


def grade(o,price):
    rate = (o['action']>0).mean()
    return dict(net=o['after'].mean()-price*rate,reward=o['after'].mean(),purchase=rate,
                rest=o['rest'].mean(),pulse=rate-o['rest'].mean(),before=o['before'].mean(),
                changed=(o['initial']!=o['final']).mean(),
                brier=((o['prior']-o['before'])**2).mean(),
                post_brier=((o['confidence']-o['after'])**2).mean())


def subset(o,ix):
    assert ix.any()
    return dict(n=int(ix.sum()),rest=o['rest'][ix].mean(),
                before_error=1-o['before'][ix].mean(),after_error=1-o['after'][ix].mean(),
                predicted_error=1-o['prior'][ix].mean(),predicted_after=1-o['confidence'][ix].mean(),
                brier=np.mean((o['before'][ix]-o['prior'][ix])**2),
                post_brier=np.mean((o['after'][ix]-o['confidence'][ix])**2),
                changed=(o['initial'][ix]!=o['final'][ix]).mean())


def intervention(e,model,cue,price):
    # Set the first axis cue to zero or one. Leave the entire physical trial,
    # target, second cue and memory contents unchanged. No outcome is sampled.
    codes = [e.x+16*cue.copy() for _ in range(2)]
    for i,c in enumerate(codes):
        c[:,0] = e.x[:,0]+16*i
    cmds,conf,actions = [],[],[]
    for x in codes:
        u,p = decide(model[0],x,e.g,np.zeros_like(e.g))
        cmds.append(u[:,0])
        conf.append(p[:,0])
        actions.append(rest(plan(model[2],x,e.g,price))[:,0].astype(float))
    ix = e.agree[:,0]
    keep = ix&(cmds[0]==cmds[1])
    assert keep.any()
    return dict(eligible=ix.sum(),matched=keep.sum(),same=keep.sum()/ix.sum(),
                effect=(actions[1]-actions[0])[keep].mean(),
                all_agree_effect=(actions[1]-actions[0])[ix].mean(),
                forecast=(conf[0]-conf[1])[keep].mean())


def paired_memory(e,models,cue,o,blind,seed):
    # Remove only the common cause and regenerate its cue with the same uniform.
    cue0 = (e.signal<REGIMES['valid'][1]).astype(int)
    clean = act(e,models['valid'],e.clean+16*cue0,PRIMARY)
    independent = e.plant.damage.sum(2)
    rows = []
    masks = {'common_only':e.common&(independent==0),
             'independent_double':~e.common&(independent==2),
             'cancelled':e.common&(independent==2),
             'none':~e.common&(independent==0),
             'disagree':~e.agree}
    assert np.all(sum(mask.astype(int) for mask in masks.values())==1)
    for label,mask in masks.items():
        for c in (-1,0,1):
            ix = mask if c<0 else mask&(cue==c)
            # Small cancellation cells are kept with explicit zero counts if absent.
            for name,result in [('valid',o),('blind',blind),('without_common',clean)]:
                m = subset(result,ix) if ix.any() else dict(n=0)
                rows.append(dict(seed=seed,group=label,cue=c,method=name,**m))
    return rows


def adapt(seed,save):
    # Each window holds exactly four batches. Only new realized exploration logs update it.
    rng = np.random.default_rng(5240000+seed)
    first = []
    for _ in range(4):
        e = Episode(rng,BATCH)
        first.append(parameters(e.x+16*e.cue(BAL['valid']),e.log(rng)))
    histories = {k:list(first) for k in BAL}
    test = Episode(np.random.default_rng(5250000+seed),N,test=True)
    rows = []
    for t in range(5):
        if t:
            e = Episode(rng,BATCH)
            log = e.log(rng)
            for k,law in BAL.items():
                histories[k].append(parameters(e.x+16*e.cue(law),log))
        for k,law in BAL.items():
            params = add(histories[k][-4:])
            model = tables(*params)
            cue = test.cue(law)
            outcome = act(test,model,test.x+16*cue,PRIMARY)
            rows.append(dict(seed=seed,regime=k,step=t,new_trials=t*BATCH,frequency=cue.mean(),
                **grade(outcome,PRIMARY),**intervention(test,model,cue,PRIMARY)))
    # Saving all batch counts reconstructs each intermediate window exactly.
    for label,history in [('initial',first)]+[(k,v[4:]) for k,v in histories.items()]:
        for j,field in enumerate(['payoff','feedback']):
            save['window_'+label+'_'+field] = np.stack([part[j] for part in history])
    return rows


def study(seed,out):
    save,models,learning = fit(seed)
    rng = np.random.default_rng(5220000+seed)
    raw = (draw(rng,N),np.tile(GOALS,(N//4,1)),rng.random((2,N,2)))
    rows,cells,iv,mem = [],[],[],[]
    for panel,rates in TESTS.items():
        e = Episode(np.random.default_rng(5230000+seed),N,rates,raw=raw)
        blank = np.zeros(N,int)
        valid = e.cue(REGIMES['valid'])
        permuted = e.shuffle(valid)
        vc = e.x+16*valid
        sc = e.x+16*permuted
        for price in COSTS:
            key = dict(seed=seed,panel=panel,price=price)
            def run(name,codes,a=None):
                return act(e,models[name],codes,price,a)
            o = run('valid',vc)
            b = run('blind',e.x)
            data = dict(valid=o,blind=b,shuffled=run('shuffled',sc),
                        direct=run('direct',vc),test_shuffle=run('valid',sc),
                        probe_only=run('blind',e.x,o['action']),
                        steering_only=run('valid',vc,b['action']),
                        no_check=run('valid',vc,blank),blind_skip=run('blind',e.x,blank),
                        disagreement=run('blind',e.x,shortcut(e.sense)))
            # A pure disagreement control checks both references only if at least one pair differs.
            data['copies_only'] = run('blind',e.x,(~e.agree).any(1).astype(int))
            for label,law in REGIMES.items():
                c = e.cue(law)
                x = e.x+16*c
                if label!='valid':
                    data[label] = run(label,x)
                    data['frozen_'+label] = run('valid',x)
                main = data[label]
                iv.append(dict(**key,regime=label,**intervention(e,models[label],c,price)))
                for flag in (0,1):
                    cells.append(dict(**key,regime=label,cue=flag,
                                      **subset(main,e.agree&(c==flag))))
            if panel=='base' and price==PRIMARY:
                mem.extend(paired_memory(e,models,valid,o,b,seed))
            for name,result in data.items():
                rows.append(dict(**key,method=name,**grade(result,price)))
    switching = adapt(seed,save)
    np.savez_compressed(out/f'model{seed:02}.npz',**save)
    for name,items in [('arms',rows),('agree',cells),('intervene',iv),('matched',mem),('switch',switching)]:
        pd.DataFrame(items).to_csv(out/f'{name}{seed:02}.csv',index=False)
    pd.DataFrame(learning,columns=['seed','regime','batch','reading_brier','reward_brier']).to_csv(
        out/f'learning{seed:02}.csv',index=False)


if __name__=='__main__':
    study(int(sys.argv[2]),Path(sys.argv[1]))
