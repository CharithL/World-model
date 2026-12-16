"""Frozen decision tests on matched observations and common outcomes."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from study333.learner import plan,decide
from study333.experiment import shortcut
from study334.test import act,grade,rest,subset
from .world import Trials,PANELS,COSTS,PRIMARY,N,WINDOW
from .learn import fit


def intervene(e,model,swap,history,price):
    # Replace only axis 0's context label, or set its preceding count to one of
    # two complementary extremes. The 4 current bits, other axis and goal stay fixed.
    choices,actions,confidence = [],[],[]
    for atypical in (0,1):
        x = e.full.copy()
        expected = e.first[:,0]^atypical
        code = WINDOW*expected if history else expected^swap
        x[:,0] = e.x[:,0]+16*code
        cmd,prob = decide(model[0],x,e.g,np.zeros_like(e.g))
        choices.append(cmd[:,0])
        confidence.append(prob[:,0])
        actions.append(rest(plan(model[2],x,e.g,price))[:,0].astype(float))
    ix = e.agree[:,0]
    same = ix&(choices[0]==choices[1])
    assert same.any()
    return dict(eligible=ix.sum(),matched=same.sum(),retained=same.sum()/ix.sum(),
                typical=actions[0][same].mean(),atypical=actions[1][same].mean(),
                effect=(actions[1]-actions[0])[same].mean(),
                unfiltered=(actions[1]-actions[0])[ix].mean(),
                forecast=(confidence[0]-confidence[1])[same].mean())


def risk(e,records,info,history):
    rows = []
    # Group only by actual observations on the evaluated axis.
    typical = ((e.feature>WINDOW//2)==e.first) if history else e.typical
    # A separate analyst-only split identifies when the recorded sign is wrong.
    for label,mask in [('typical',typical),('atypical',~typical)]:
        for group,ix in [('all',mask),('wrong',mask&e.wrong),('right',mask&~e.wrong),
                         ('shared',mask&e.common&(e.plant.damage.sum(2)==0))]:
            take = ix&e.agree
            assert take.any()
            for name in ('full','blind','direct','shuffled'):
                rows.append(dict(**info,match=label,group=group,arm=name,
                                 wrong_sign=e.wrong[take].mean(),**subset(records[name],take)))
    return rows


def evaluate(seed,out):
    save = {}
    arms,iv,cells,curves,priors = [],[],[],[],[]
    blank = np.zeros(N,int)
    for history in (False,True):
        kind = 'history' if history else 'label'
        params,models,learning,prior = fit(seed,history)
        save.update({kind+'_'+k:v for k,v in params.items()})
        curves.extend(dict(kind=kind,**row) for row in learning)
        priors.extend(dict(seed=seed,kind=kind,feature=i,p_rest_one=p) for i,p in enumerate(prior))
        rng = np.random.default_rng((5340000 if history else 5330000)+seed)
        t = Trials(rng,N,seed%2,history,test=True)
        for panel,setting in PANELS.items():
            e = t.episode(*setting)
            for price in (COSTS if panel=='base' else (PRIMARY,)):
                info = dict(seed=seed,kind=kind,panel=panel,price=price)
                def run(name,x,a=None):
                    return act(e,models[name],x,price,a)
                full,blind = run('full',e.full),run('blind',e.x)
                records = dict(full=full,blind=blind,shuffled=run('shuffled',e.permuted),
                    test_shuffle=run('full',e.permuted),direct=run('direct',e.full),
                    skip=run('full',e.full,blank),blind_skip=run('blind',e.x,blank),
                    probe_only=run('blind',e.x,full['action']),
                    steering_only=run('full',e.full,blind['action']),
                    disagreement=run('blind',e.x,shortcut(e.sense)))
                if panel=='symmetric':
                    records['neutral'] = run('neutral',e.full)
                    records['neutral_shuffled'] = run('neutral_shuffled',e.permuted)
                for name,o in records.items():
                    arms.append(dict(**info,arm=name,**grade(o,price)))
                if price==PRIMARY and panel in ('base','symmetric'):
                    model = models['full' if panel=='base' else 'neutral']
                    iv.append(dict(**info,**intervene(e,model,seed%2,history,price)))
                if panel=='base' and price==PRIMARY:
                    cells.extend(risk(e,records,info,history))
    np.savez_compressed(out/f'model{seed:02}.npz',**save)
    for key,data in [('arms',arms),('interventions',iv),('cells',cells),('training',curves),('priors',priors)]:
        pd.DataFrame(data).to_csv(out/f'{key}{seed:02}.csv',index=False)


if __name__=='__main__':
    evaluate(int(sys.argv[2]),Path(sys.argv[1]))
