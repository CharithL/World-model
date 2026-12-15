"""Matched diagnostic substitutions. Potential outcomes and labels stay in the evaluator."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from study325.data import I, N, accuracy, subset
from study326.study import mix
from study331.learner import decode
from study332.world import World, MODES
from study332.diagnostics import models, known, traces, stress, query_weights, platt, calibrate


def money(stake, y):
    return (2+(stake[:,None,:]*y).sum(2))/4


def gaps(w, y):
    stake = w.stake.astype(float)/127
    u = money(stake,y)
    return u, u[:,0]-u[:,1]


def preflight(tmp,out,pair):
    w = World(tmp,pair)
    w.log(out)
    if 8<=pair<12:
        return
    lines = []
    for key in MODES:
        route,past = w.path(key,'standard')
        c,task,y,v,err = w.query(np.full(N,48),route,past)
        _,d = gaps(w,y[I,c])
        _,other = gaps(w,y[I,1-c])
        high = abs(d)>=.1
        sensitive = high & (abs(other)>=.1) & (d*other<0)
        lines.append([pair,key,high.sum(),sensitive.sum()])
    pd.DataFrame(lines,columns=['pair','mode','high','opposed']).to_csv(out/f'n{pair}.csv',index=False)


def screen(out):
    files = sorted(out.glob('n*.csv'))
    assert len(files)==12
    count = pd.concat([pd.read_csv(f) for f in files])
    count.sort_values(['pair','mode']).to_csv(out/'eligibility.csv',index=False)
    for f in files:
        f.unlink()
    # Either direction alone supplies >=500 unique lifetimes for every frozen fit.
    assert count[count.pair<8].groupby('mode').high.sum().min()>=500, 'STOP: too few high-gap cases'


def calibration(g,y):
    p = np.clip((1+g.astype(float))*.5,0,1)
    err = p-y
    cell = np.minimum((p*10).astype(int),9)
    return np.mean(err**2), abs(np.bincount(cell,weights=err)).sum()/len(p)


def check_difference(task,err,ambiguity,check):
    # Standardise over common support. Each stratum gets its overlap count as weight.
    key = 5*(task-1)+np.minimum((ambiguity*5).astype(int),4)
    n = np.bincount(2*key+err,minlength=20).reshape(-1,2)
    rate = np.bincount(2*key+err,weights=check,minlength=20).reshape(-1,2)/np.maximum(n,1)
    return np.average(rate[:,1]-rate[:,0],weights=n.min(1))


def score(w,info,query,valid,gs,masked,metrics,choices):
    route,task,outcomes,values,err = query
    y,other = outcomes[I,route],outcomes[I,1-route]
    u,d = gaps(w,y)
    _,d2 = gaps(w,other)
    high = valid & (abs(d)>=.10)
    sensitive = high & (abs(d2)>=.10) & (d*d2<0)
    assert sensitive.any()
    linear = np.column_stack([np.ones(N),w.stake.astype(float)/127])
    exact = np.concatenate([np.zeros_like(outcomes[...,:1]),outcomes],axis=-1).astype(float)
    panels = {}
    for ti,name in [(1,'majority'),(2,'parity')]:
        for ev,label in enumerate(('answer','check')):
            discord,opp = subset(y,other,task,ti,ev)
            panels[name+'_'+label] = (ev,valid & discord,valid & opp)
    # Evaluate true conditional outcomes at each of four gates, plus the joint oracle.
    arms = {'online':(gs['online'],values)}
    arms.update({k:(g,values) for k,g in gs.items()})
    for k in ('online','hard','blend','blend_hard','true_route'):
        arms['exact_'+k] = gs[k],exact
    if masked is not None:
        arms['no_scores_any'] = gs['no_scores'],masked
        arms['no_query_scores'] = gs['online'],masked
    actions = {}
    for k,(g,v) in arms.items():
        assert np.isfinite(g).all() and abs(g).max()<1.00001
        m = mix(v,g)
        actions[k] = np.sign(((m[:,0]-m[:,1])*linear).sum(1))
        selected = actions[k]
        good = .5+.5*np.sign(selected*d)
        regret = abs(d)*(1-good)
        if k=='exact_true_route':
            assert regret.max()<1.e-12
        identity = .5+.5*np.sign(g)*(1-2*route)
        check = .5+.25*((1+selected)*y[:,0,1]+(1-selected)*y[:,1,1])
        ref = 'blend' if k=='degraded_blend' else 'online'
        brier,ece = calibration(g[valid],1-route[valid])
        r = dict(**info,method=k,n=valid.sum(),n_high=high.sum(),n_opp=sensitive.sum(),
                 identification=identity[valid].mean(),brier=brier,ece=ece,
                 changed=(selected[valid]!=actions[ref][valid]).mean(),
                 check=check[valid].mean(),error_check=check_difference(task[valid],err[valid],
                       abs(gs['filter'][valid]),check[valid]))
        if k in ('online','blend','cal_online','cal_blend'):
            r['intercept'],r['slope'] = platt(g[valid],1-route[valid])
        for prefix,ix in [('all',valid),('high',high),('opp',sensitive)]:
            r[prefix+'_id'] = identity[ix].mean()
            r[prefix+'_accuracy'] = good[ix].mean()
            r[prefix+'_regret'] = regret[ix].mean()
            r[prefix+'_utility'] = (u.max(1)-regret)[ix].mean()
        aa = [accuracy(m,y,ev) for ev in range(2)]
        scores,ids = [],[]
        for endpoint,(ev,discord,opp) in panels.items():
            for label,ix in [('discordant',discord),('opposite',opp)]:
                assert ix.any()
                acc,mid = aa[ev][ix].mean(),identity[ix].mean()
                choices.append(dict(**info,method=k,endpoint=endpoint,panel=label,
                                    n=ix.sum(),accuracy=acc,identification=mid))
                if label=='opposite':
                    scores.append(acc)
                    ids.append(mid)
        r.update(macro=np.mean(scores),macro_id=np.mean(ids),
                 answer=np.mean(scores[::2]),check_choice=np.mean(scores[1::2]))
        metrics.append(r)


def evaluate(tmp,out,pair):
    w = World(tmp,pair)
    beta = np.load(out/'calibration.npy')
    metrics, choices = [],[]
    for schedule in ('standard','early'):
        times = {'scheduled':(np.full(N,48),np.ones(N,bool)),'sixth':w.when(schedule)}
        for mode in MODES:
            path,past = w.path(mode,schedule)
            oracle = known(w,past,schedule)
            queries = {k:w.query(t,path,past) for k,(t,_) in times.items()}
            masked = w.query(times['scheduled'][0],path,past,mask=True)[3] if schedule=='standard' else None
            for r,net,dec in models():
                fc = decode(w.scores,dec)
                tr = traces(w,net,past,fc)
                for timing,(t,valid) in times.items():
                    gs = query_weights(tr,w,past,fc,t,beta[r],path[I,t],oracle)
                    special = timing=='scheduled' and schedule=='standard'
                    if special:
                        gs.update(stress(w,net,past,fc,gs['online'],r))
                    info = dict(pair=pair,fit=r,mode=mode,schedule=schedule,timing=timing)
                    score(w,info,queries[timing],valid,gs,masked if special else None,metrics,choices)
    for key,rows in [('metrics',metrics),('choices',choices)]:
        pd.DataFrame(rows).to_csv(out/f'{key}{pair:02}.csv',index=False)


if __name__ == '__main__':
    tmp,out,op = Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]
    if op=='calibrate':
        screen(out)
        calibrate(tmp,out)
    elif op=='screen':
        preflight(tmp,out,int(sys.argv[4]))
    elif op=='evaluate':
        evaluate(tmp,out,int(sys.argv[4]))
    else:
        raise ValueError(op)
