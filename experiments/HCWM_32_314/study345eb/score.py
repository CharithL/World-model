"""Seed is the sampling unit. No resampling of individual decisions."""
import csv
import numpy as np
from scipy.stats import beta

N = 32


def save(path, rows):
    with path.open('w', newline='') as f:
        dw = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        dw.writeheader()
        dw.writerows(rows)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def summarize(out):
    info = read(out/'seeds.csv')
    scores = read(out/'scores.csv')
    names = list(dict.fromkeys(row['model'] for row in scores))
    assert len(names) == 9 and len(scores) == 9*N
    models = {k: [r for r in scores if r['model'] == k] for k in names}
    for rows in [info, *models.values()]:
        assert [int(r['seed']) for r in rows] == list(range(N))
    def col(rows, key):
        x = np.array([float(r[key]) for r in rows])
        assert np.all(np.isfinite(x)) and np.all((0 <= x) & (x <= 1))
        return x
    def metric(key, name='discovered'):
        return col(models[name], key)
    out_rows = []
    for key in list(scores[0])[2:]:
        for name in names:
            x = metric(key, name)
            out_rows.append(dict(metric=key, model=name, mean=x.mean(), sd=x.std(ddof=1),
                                 minimum=x.min(), maximum=x.max()))
    save(out/'summary.csv', out_rows)
    gates = []
    def gate(group, criterion, success):
        gates.append((group, criterion, int(success.sum())))
    gate('route', 'Actor reproduction >= .99', col(info, 'actor_accuracy') >= .99)
    gate('route', 'Exact two channels', col(info, 'found') == 1)
    gate('route', 'No admission after conditional shuffle', col(info, 'false_shuffled') == 0)
    gate('route', 'No admission on aligned only', col(info, 'false_aligned') == 0)
    gate('route', 'No singleton crosses screen', col(info, 'single') == 0)
    gate('use', 'Reader accuracy >= .90', metric('readers') >= .90)
    gate('use', 'Unseen triples >= .80', metric('held') >= .80)
    gate('use', 'World accuracy >= .95', metric('world') >= .95)
    gate('use', 'Reader advantage vs locked >= .25', metric('readers')-metric('readers','locked') >= .25)
    gate('use', 'Reader advantage vs random >= .25', metric('readers')-metric('readers','random') >= .25)
    gate('intervention', 'Memory tracking >= .85 and world leakage <= .05',
         (metric('memory_track') >= .85) & (metric('world_leak') <= .05))
    gate('intervention', 'World tracking >= .95 and reader leakage <= .05',
         (metric('world_track') >= .95) & (metric('reader_leak') <= .05))
    gate('intervention', 'Rekey and nuisance changes each <= .05',
         (metric('rekey_change') <= .05) & (metric('noise_change') <= .05))
    gate('specificity', 'Unseen advantage vs full RNN >= .05', metric('held')-metric('held','full') >= .05)
    gate('specificity', 'Unseen advantage vs fitted table >= .05', metric('held')-metric('held','table') >= .05)
    gate('specificity', 'Raw and residual score arrays differ', col(info, 'raw_tie') == 0)
    assert len(gates) == 16
    tests = []
    tail = .05/(2*len(gates))
    for j, (group, label, k) in enumerate(gates, 1):
        lo = float(beta.ppf(tail, k, N-k+1)) if k else 0.
        hi = float(beta.ppf(1-tail, k+1, N-k)) if k < N else 1.
        decision = 'PASS' if lo > .70 else 'FAIL' if hi < .70 else 'INCONCLUSIVE'
        tests.append(dict(id=j, group=group, criterion=label, successes=k, n=N,
                          fraction=k/N, lower=lo, upper=hi, decision=decision))
    save(out/'gates.csv', tests)
    for row in tests:
        print(row['id'], row['decision'], row['successes'], '/', N, row['criterion'])
