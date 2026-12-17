"""Seed-level summaries and simultaneous decisions."""
import csv
import numpy as np
from scipy.stats import beta

SEEDS = list(range(200,232))


def save(path, rows):
    with path.open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def summarize(root):
    info, scores = read(root/'selection.csv'), read(root/'scores.csv')
    models = ('locked','selected','random','full','factor','table',
              'copy_rule','priced_mismatch')
    groups = {m:[r for r in scores if r['model']==m] for m in models}
    assert [int(r['seed']) for r in info] == SEEDS
    assert all([int(r['seed']) for r in rows] == SEEDS for rows in groups.values())
    def values(key,model='selected'):
        x = np.array([float(r[key]) for r in groups[model]])
        assert np.all(np.isfinite(x))
        return x
    summary=[]
    for key in list(scores[0])[2:]:
        for model in models:
            x=values(key,model)
            summary.append(dict(metric=key,model=model,mean=x.mean(),sd=x.std(ddof=1),
                                minimum=x.min(),maximum=x.max()))
    save(root/'summary.csv',summary)
    base = lambda key: np.array([float(r[key]) for r in info])
    tests=[
      ('Exact anonymous pair selected',base('found')==1),
      ('No admission after conditional shuffle',base('false_shuffle')==0),
      ('No admission on aligned memories',base('false_aligned')==0),
      ('No singleton reaches threshold',base('single')==0),
      ('Selected action accuracy >= .90',values('accuracy')>=.90),
      ('Selected held-out accuracy >= .80',values('held_accuracy')>=.80),
      ('Selected held-out regret <= .05',values('held_regret')<=.05),
      ('Accuracy gain over locked >= .20',values('accuracy')-values('accuracy','locked')>=.20),
      ('Accuracy gain over random >= .20',values('accuracy')-values('accuracy','random')>=.20),
      ('Memory-edit accuracy >= .80',values('memory_accuracy')>=.80),
      ('World-edit accuracy >= .80',values('world_accuracy')>=.80),
      ('Rekey and nuisance changes <= .05',
       (values('rekey_change')<=.05)&(values('noise_change')<=.05)),
      ('Factor held-out accuracy >= .95',values('held_accuracy','factor')>=.95),
      ('Factor held-out regret <= .01',values('held_regret','factor')<=.01),
      ('Selected held-out within .05 of factor',
       values('held_accuracy')>=values('held_accuracy','factor')-.05),
      ('Selected held-out gain over direct table >= .10',
       values('held_accuracy')-values('held_accuracy','table')>=.10),
      ('Selected held-out gain over full-channel RNN >= .05',
       values('held_accuracy')-values('held_accuracy','full')>=.05),
      ('Selected held-out gain over factor >= .05',
       values('held_accuracy')-values('held_accuracy','factor')>=.05),
      ('Some raw and residual candidate scores differ',base('raw_equal')==0),
      ('Copy rule incurs positive held-out regret',values('held_regret','copy_rule')>0)]
    assert len(tests)==20
    n=len(SEEDS); tail=.05/(2*len(tests)); output=[]
    for j,(label,ok) in enumerate(tests,1):
        k=int(ok.sum())
        lo=float(beta.ppf(tail,k,n-k+1)) if k else 0.
        hi=float(beta.ppf(1-tail,k+1,n-k)) if k<n else 1.
        decision='PASS' if lo>.70 else 'FAIL' if hi<.70 else 'INCONCLUSIVE'
        output.append(dict(id=j,criterion=label,successes=k,n=n,fraction=k/n,
                           lower=lo,upper=hi,decision=decision))
        print(j,decision,k,'/',n,label)
    save(root/'gates.csv',output)
