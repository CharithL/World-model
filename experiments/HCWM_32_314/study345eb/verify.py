"""Check exported policy behavior without optimizing any weights."""
from pathlib import Path
import sys
import numpy as np
from score import N, read
from task import design, tag, probes, measure, predict
from discovery import lookup


def decode(text):
    return () if text == '-' else tuple(int(v) for v in text)


def main(root):
    seeds = read(root/'seeds.csv')
    log = read(root/'selection.csv')
    scores = read(root/'scores.csv')
    assert len(seeds) == N and len(log) == 3*N and len(scores) == 9*N
    count = 0
    for seed, meta in enumerate(seeds):
        slots, pi = design(seed)
        assert meta['slots'] == tag(slots) and meta['pi'] == tag(pi)
        assert int(meta['seed']) == seed
        models, tables = {}, []
        for row in read(root/'weights'/f'seed{seed:02}.csv'):
            name, key = row['model'], row['array']
            table = name.startswith('table')
            dims = tuple(map(int, row['shape'].split('x')))
            arr = np.fromstring(row['row_major'], sep=' ', dtype=float if table else 'f').reshape(dims)
            if table:
                tables.append((decode(key), arr))
            else:
                models.setdefault(name, {})[key] = arr
        assert len(tables) == 3 and len(models) == 6
        selected = next(r['choice'] for r in log if int(r['seed']) == seed and r['condition'] == 'active')
        masks = dict(base=(), locked=(), random=decode(meta['random_pair']),
                     discovered=decode(selected), full=tuple(range(8)))
        m, scenes, truth = probes(seed, slots, models['actor'])
        assert float(meta['actor_accuracy']) == np.mean(truth['base'][:, 1:] == np.column_stack((m, pi[m])))
        for name in (*masks, 'table'):
            pred = {k: lookup(tables, w, s) if name == 'table' else predict(models[name], masks[name], w, s)
                    for k, (w, s) in scenes.items()}
            metrics = measure(pred, truth, m)
            expected = next(r for r in scores if int(r['seed']) == seed and r['model'] == name)
            for key, value in metrics.items():
                assert value == float(expected[key]), (seed, name, key)
                count += 1
    print('Reloaded', N, 'seeds. Exact metric matches for saved monitors and tables:', count)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
