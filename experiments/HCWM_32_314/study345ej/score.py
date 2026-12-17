"""Frozen aggregate decisions for HCWM 3.45E-J."""
import csv
import numpy as np

SEEDS=tuple(range(400,416))


def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)


def summarize(out):
    with (out/'scores.csv').open() as f:rows=list(csv.DictReader(f))
    for r in rows:
        for k in r:
            if k not in ('seed','split'):r[k]=float(r[k])
        r['seed']=int(r['seed'])
    selected={r['seed']:r for r in rows if r['split']=='selected'}
    held={r['seed']:r for r in rows if r['split']=='held'}
    tests=[]
    def add(label,values,need=12):
        passed=sum(values);tests.append(dict(id=len(tests)+1,criterion=label,
             passed_seeds=passed,total_seeds=len(values),decision='PASS' if passed>=need else 'FAIL'))
    add('Selected belief MAE <= .06',[selected[s]['mae']<=.06 for s in SEEDS])
    add('Held belief MAE <= .08',[held[s]['mae']<=.08 for s in SEEDS])
    add('Selected repair regret <= .01',[selected[s]['regret']<=.01 for s in SEEDS])
    add('Held repair regret <= .015',[held[s]['regret']<=.015 for s in SEEDS])
    add('Selected gain over memoryless >= .03',[selected[s]['memoryless_regret']-selected[s]['regret']>=.03 for s in SEEDS])
    add('Selected gain over four-step table >= .005',[selected[s]['window4_regret']-selected[s]['regret']>=.005 for s in SEEDS])
    add('Selected gain over raw last bit >= .005',[selected[s]['last_bit_regret']-selected[s]['regret']>=.005 for s in SEEDS])
    add('Probe-sign inversion regret increase >= .01',[selected[s]['inverted_regret']-selected[s]['intervention_normal_regret']>=.01 for s in SEEDS])
    add('Recurrence neutralization regret increase >= .01',[selected[s]['neutral_regret']-selected[s]['intervention_normal_regret']>=.01 for s in SEEDS])
    add('Opposite donor belief separation >= .20',[selected[s]['donor_separation']>=.20 for s in SEEDS])
    add('Recurrent regret within .01 of exact on selected and held',[selected[s]['regret']-selected[s]['exact_regret']<=.01 and held[s]['regret']-held[s]['exact_regret']<=.01 for s in SEEDS])
    add('Exact Bayesian regret is zero',[selected[s]['exact_regret']<=1e-12 and held[s]['exact_regret']<=1e-12 for s in SEEDS],16)
    add('Reward-only recurrence equals memoryless',[abs(selected[s]['reward_only_regret']-selected[s]['memoryless_regret'])<=1e-12 for s in SEEDS],16)
    add('External and internal metrics are identical',[abs(selected[s]['external_regret']-selected[s]['regret'])<=1e-15 and abs(held[s]['external_regret']-held[s]['regret'])<=1e-15 for s in SEEDS],16)
    add('Recurrent learner exceeds matched external by .01',[selected[s]['external_regret']-selected[s]['regret']>=.01 for s in SEEDS])
    add('Recurrent learner exceeds exact Bayesian by .01',[selected[s]['exact_regret']-selected[s]['regret']>=.01 for s in SEEDS])
    with (out/'active.csv').open() as f: active=list(csv.DictReader(f))
    cells=[[{k:float(v) for k,v in d.items()} for d in active if int(d['seed'])==s] for s in SEEDS]
    assert all(len(g)==5 for g in cells)
    add('Active advantage vs interval3 >= .01 at selected cell',[g[0]['neural']-g[0]['interval3']>=.01 for g in cells])
    add('All active paired deficits to Bayesian <= .01',[max(v['bayes']-v['neural'] for v in g)<=.01 for g in cells])
    add('Active source relabeling reward shift <= .005',[abs(g[0]['neural']-g[1]['neural'])<=.005 for g in cells])
    add('All service actions, probes and rewards match',[sum(v['service_mismatch'] for v in g)==0 for g in cells],16)
    add('Active gain vs fitted table >= .005 selected',[g[0]['neural']-g[0]['fitted']>=.005 for g in cells])
    add('Active gain vs delayed-reward RNN >= .005 selected',[g[0]['neural']-g[0]['delayed_rnn']>=.005 for g in cells])
    add('Donor changes at least .10 of repairs',[selected[s]['donor_action_change']>=.10 for s in SEEDS])
    save(out/'gates.csv',tests)
    summary=[]
    for split,group in (('selected',selected),('held',held)):
        for metric in ('mae','regret','exact_regret','last_bit_regret','window4_regret','memoryless_regret','inverted_regret','neutral_regret','donor_separation','donor_action_change','fitted_regret','delayed_rnn_regret'):
            a=np.array([group[s][metric] for s in SEEDS])
            summary.append(dict(split=split,metric=metric,mean=a.mean(),minimum=a.min(),maximum=a.max()))
    save(out/'summary.csv',summary)
    for t in tests:print(t['id'],t['decision'],t['passed_seeds'],'/',t['total_seeds'],t['criterion'])
