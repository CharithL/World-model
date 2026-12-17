import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import sys
import scipy
import numpy as np
from scipy.stats import beta
from routing import one, assess
from network import gradient_check
from score import save, read

SEEDS = list(range(100, 132))


def summarize(out):
    scores = read(out/'scores.csv')
    info = read(out/'routes.csv')
    assert [int(r['seed']) for r in info] == SEEDS
    groups = {name: [r for r in scores if r['model'] == name] for name in
              ('joint', 'routed', 'sham', 'joint_cut', 'routed_mix', 'table', 'copy_A')}
    assert len(scores) == 7*len(SEEDS)
    for rows in groups.values():
        assert [int(r['seed']) for r in rows] == SEEDS
    def col(key, name='routed'):
        x = np.array([float(r[key]) for r in groups[name]])
        assert np.all((0 <= x) & (x <= 1))
        return x
    summary = []
    for key in list(scores[0])[2:]:
        for model in groups:
            x = col(key, model)
            summary.append(dict(metric=key, model=model, mean=x.mean(), sd=x.std(ddof=1),
                                minimum=x.min(), maximum=x.max()))
    save(out/'summary.csv', summary)
    conditions = [
        ('Exact pair and WPP route', np.array([int(r['match']) for r in info])),
        ('Reader >= .90', col('readers') >= .90),
        ('Held-out >= .80', col('held') >= .80),
        ('World >= .95', col('world') >= .95),
        ('Held-out gain vs joint >= .30', col('held')-col('held','joint') >= .30),
        ('Held-out gain vs sham >= .30', col('held')-col('held','sham') >= .30),
        ('Reader leakage reduction vs joint >= .20', col('reader_leak','joint')-col('reader_leak') >= .20),
        ('Memory tracking >= .85 and world leakage <= .05',
         (col('memory_track') >= .85) & (col('world_leak') <= .05)),
        ('World tracking >= .95 and reader leakage <= .05',
         (col('world_track') >= .95) & (col('reader_leak') <= .05)),
        ('Rekey and nuisance changes <= .05', (col('rekey_change') <= .05) & (col('noise_change') <= .05)),
        ('Held-out gain vs joint with test-only routing >= .10', col('held')-col('held','joint_cut') >= .10),
        ('Held-out gain vs routed with test-only mixing >= .10', col('held')-col('held','routed_mix') >= .10),
        ('Held-out within .02 of fitted table or better', col('held') >= col('held','table')-.02),
        ('Held-out gain vs fitted table >= .05', col('held')-col('held','table') >= .05)]
    assert len(conditions) == 14
    n, tail = len(SEEDS), .05/(2*len(conditions))
    tests = []
    for j, (label, x) in enumerate(conditions, 1):
        k = int(x.sum())
        lo = float(beta.ppf(tail, k, n-k+1)) if k else 0.
        hi = float(beta.ppf(1-tail, k+1, n-k)) if k < n else 1.
        flag = 'PASS' if lo > .7 else 'FAIL' if hi < .7 else 'INCONCLUSIVE'
        tests.append(dict(id=j, criterion=label, successes=k, n=n, fraction=k/n,
                          lower=lo, upper=hi, decision=flag))
        print(j, flag, k, '/', n, label)
    save(out/'gates.csv', tests)


def reload(out):
    def decode(t):
        return tuple(map(int, t)) if t != '-' else ()
    records, scores = read(out/'routes.csv'), read(out/'scores.csv')
    assert len(records) == 32 and len(scores) == 224
    count = 0
    for seed, row in zip(SEEDS, records):
        assert int(row['seed']) == seed
        nets, tables = {}, []
        for a in read(out/'weights'/f'seed{seed}.csv'):
            key, name = a['array'], a['model']
            tab = name.startswith('table')
            shape = tuple(map(int, a['shape'].split('x')))
            v = np.fromstring(a['row_major'], sep=' ', dtype=float if tab else 'f').reshape(shape)
            if tab:
                tables.append((decode(key), v))
            else:
                nets.setdefault(name, {})[key] = v
        assert len(nets) == 5 and len(tables) == 3
        observed = assess(seed, decode(row['choice']), tuple(row['route']), nets, tables)
        expected = [r for r in scores if int(r['seed']) == seed]
        assert len(observed) == len(expected) == 7
        for a, b in zip(observed, expected):
            assert a['model'] == b['model']
            for key in list(a)[2:]:
                assert a[key] == float(b[key])
                count += 1
    print('Exact comparisons after parameter reload', count)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    parser.add_argument('--reload', action='store_true')
    args = parser.parse_args()
    out = args.out
    if args.reload:
        return reload(out)
    out.mkdir(exist_ok=False, parents=True)
    (out/'weights').mkdir()
    print(sys.version.split()[0], np.__version__, scipy.__version__)
    gradient_check()
    print('gradient check passed')
    routes, candidates, scores = [], [], []
    with ProcessPoolExecutor(max_workers=6) as pool:
        for r, c, s in pool.map(one, [(seed, out) for seed in SEEDS]):
            print('completed', r['seed'], flush=True)
            routes.append(r)
            candidates.append(c)
            scores.extend(s)
    save(out/'routes.csv', routes)
    save(out/'candidates.csv', candidates)
    save(out/'scores.csv', scores)
    summarize(out)
    files = sorted(out.rglob('*.csv'))
    assert len(files) == 37
    with (out/'manifest.sha256').open('w') as f:
        for p in files:
            print(hashlib.sha256(p.read_bytes()).hexdigest(), ' '+str(p.relative_to(out)), file=f)
    print('files', len(files), 'manifest', hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
