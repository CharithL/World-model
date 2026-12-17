import csv
import numpy as np
from scipy.stats import beta

SEEDS=list(range(300,332))
MODELS=('active','inverted','neutral','passive','flat_table','equality_table',
        'generic','content','always_probe')


def save(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)


def read(path):
    with path.open() as f:return list(csv.DictReader(f))


def summarize(root):
    rows=read(root/'scores.csv')
    groups={m:[r for r in rows if r['model']==m] for m in MODELS}
    assert all([int(r['seed']) for r in x]==SEEDS for x in groups.values())
    def col(key,model='active'):
        x=np.array([float(r[key]) for r in groups[model]])
        assert np.all(np.isfinite(x))
        return x
    summary=[]
    for key in list(rows[0])[2:]:
        for model in MODELS:
            x=col(key,model)
            summary.append(dict(metric=key,model=model,mean=x.mean(),
                                sd=x.std(ddof=1),minimum=x.min(),maximum=x.max()))
    save(root/'summary.csv',summary)
    tests=[
      ('Active regret <= .03',col('regret')<=.03),
      ('Active held-out regret <= .04',col('held_regret')<=.04),
      ('Active optimal-state fraction >= .85',col('optimal')>=.85),
      ('Active held-out optimal fraction >= .80',col('held_optimal')>=.80),
      ('Reward gain over passive >= .15',col('reward')-col('reward','passive')>=.15),
      ('Reward gain over content-only >= .15',col('reward')-col('reward','content')>=.15),
      ('Held reward gain over flat table >= .10',
       col('held_reward')-col('held_reward','flat_table')>=.10),
      ('Inverted-signal reward loss >= .15',col('reward')-col('reward','inverted')>=.15),
      ('Neutralized-signal reward loss >= .15',col('reward')-col('reward','neutral')>=.15),
      ('Probe rate at cost 1/2 <= .05',col('probe_p6')<=.05),
      ('Probe rate at cost 1/8 within .10 of 9/16',
       np.abs(col('probe_p4')-9/16)<=.10),
      ('Probe rate at cost 1/16 within .10 of 15/16',
       np.abs(col('probe_p3')-15/16)<=.10),
      ('Source-flip final accuracy >= .90',col('source_flip_accuracy')>=.90),
      ('Generic causal rule has zero regret',col('regret','generic')==0),
      ('Active regret within .03 of equality table',
       col('regret')<=col('regret','equality_table')+.03),
      ('Active reward gain over equality table >= .05',
       col('reward')-col('reward','equality_table')>=.05),
      ('Active reward gain over always probe >= .02',
       col('reward')-col('reward','always_probe')>=.02),
      ('Active reward gain over generic rule >= .05',
       col('reward')-col('reward','generic')>=.05),
      ('Equality table has positive regret',col('regret','equality_table')>0),
      ('Generic one-bit rule has positive regret',col('regret','generic')>0)]
    n=len(SEEDS);tail=.05/(2*len(tests));out=[]
    for j,(label,ok) in enumerate(tests,1):
        k=int(ok.sum());lo=float(beta.ppf(tail,k,n-k+1)) if k else 0.
        hi=float(beta.ppf(1-tail,k+1,n-k)) if k<n else 1.
        decision='PASS' if lo>.70 else 'FAIL' if hi<.70 else 'INCONCLUSIVE'
        out.append(dict(id=j,criterion=label,successes=k,n=n,fraction=k/n,
                        lower=lo,upper=hi,decision=decision))
        print(j,decision,k,'/',n,label)
    save(root/'gates.csv',out)
