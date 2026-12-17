"""One paired replication per seed. Export every fit before opening test probes."""
import csv
from pathlib import Path
import numpy as np
from network import rng, initial, fit
from task import (PAIRS, POOL, actor, design, sample, encode, tag, off, probes,
                  measure, predict)
from discovery import screen, table, lookup


def export(path, nets, tables):
    with path.open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['model', 'array', 'shape', 'row_major'])
        def write(name, key, v):
            text = ' '.join(format(x, '.9g') for x in v.ravel())
            assert np.array_equal(v.ravel(), np.fromstring(text, dtype='f', sep=' '))
            out.writerow([name, key, 'x'.join(map(str, v.shape)), text])
        for name, (mask, params) in nets.items():
            for k, values in params.items():
                write(name, k, values)
        for j, (mask, values) in enumerate(tables):
            # Table means can be nonbinary. Use float64 precision.
            out.writerow(['table'+str(j), tag(mask), 'x'.join(map(str, values.shape)),
                          ' '.join(format(x, '.17g') for x in values.ravel())])


def one(args):
    seed, root = args
    slots, pi = design(seed)
    pair = tuple(sorted(map(int, slots[:2])))
    frozen = actor(seed, pi)
    train = sample(seed, 10, slots, frozen)
    splits = [sample(seed, i, slots, frozen) for i in (11, 12, 13)]
    assert all(len(x[0]) == 6912 for x in [train]+splits)
    w, s, q, a, y = train
    base = fit(initial(seed, 3, 36, 3), encode(w, s, ()), q, a, y, 400, seed, 4)
    groups = dict(active=splits,
                  shuffled=[off(data, seed, 20+i) for i, data in enumerate(splits)],
                  aligned=[sample(seed, 30+i, slots, frozen, True) for i in range(3)])
    audit, details, choices = [], [], {}
    for group, data in groups.items():
        selected, summary, scores = screen(data, base)
        choices[group] = selected
        audit.append(dict(seed=seed, condition=group, **summary))
        details.append(dict(seed=seed, condition=group, **{'s'+tag(k): v for k,v in scores.items()}))
    fitted = table(train, splits[2])
    masks = dict(locked=(), discovered=choices['active'],
                 random=PAIRS[int(rng(seed, 6).integers(len(PAIRS)))], full=tuple(range(8)))
    nets = dict(actor=((), frozen), base=((), base))
    for name, mask in masks.items():
        model = fit(base, encode(w, s, mask), q, a, y, 1400, seed, 5)
        nets[name] = (mask, model)
    export(Path(root)/'weights'/f'seed{seed:02}.csv', nets, fitted)
    # Evaluation only. No fit or candidate search below this point.
    m, variants, truth = probes(seed, slots, frozen)
    intended = np.column_stack((m, pi[m]))
    info = dict(seed=seed, slots=tag(slots), pi=tag(pi), true_pair=tag(pair),
                random_pair=tag(masks['random']), actor_accuracy=(truth['base'][:, 1:] == intended).mean(),
                found=int(choices['active'] == pair), false_shuffled=int(bool(choices['shuffled'])),
                false_aligned=int(bool(choices['aligned'])), raw_tie=int(all(a['raw_equivalent'] for a in audit)),
                single=int(audit[0]['s1'] >= .01), table_sources='/'.join(tag(k) for k, _ in fitted))
    rows = []
    for name in ('base', *masks, 'table', 'copy_A', 'copy_W', 'oracle'):
        def run(kind):
            w0, s0 = variants[kind]
            if name == 'table':
                return lookup(fitted, w0, s0)
            if name == 'copy_W':
                return np.column_stack((w0, w0, w0))
            if name == 'copy_A':
                # Privileged access to the answer of the first reader only.
                return truth[kind][:, [0, 1, 1]]
            if name == 'oracle':
                # Privileged access to the designed code and the second reader permutation.
                z = s0[:, slots[:2]].sum(axis=1) % 4
                return np.column_stack((w0, z, pi[z]))
            mask, params = nets[name]
            return predict(params, mask, w0, s0)
        pred = {k: run(k) for k in variants}
        rows.append(dict(seed=seed, model=name, **measure(pred, truth, m)))
    return info, audit, details, rows
