"""The training workers consume an observation-only file, never the simulator audit arrays."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from study330.study import load
from study331.episodes import draw
from study331.learner import Tracker, decode


def prepare(tmp):
    arrays = []
    for pair in range(4):
        data = draw(tmp, pair)
        arrays.append((data.cue.prod(2)[:, :-1], data.past(data.route['train']), data.signals))
    tag, past, scores = [np.concatenate(block) for block in zip(*arrays)]
    np.savez(tmp / 'observations.npz', tag=tag, past=past, scores=scores)


def audit(tag, past, forecasts, out):
    tracker = Tracker(4350100)
    tracker.w = [w.astype(float) for w in tracker.w]
    q, p, f = [x[:17].astype(float) for x in (tag, past, forecasts)]
    _, grads, pred = tracker.gradient(q, p, f)
    changed = p.copy()
    changed[:, 17:] *= -1
    altered = tracker.gradient(q, changed, f)[2]
    assert np.array_equal(pred[:, :18], altered[:, :18])
    assert np.any(pred[:, 18:] != altered[:, 18:])
    rows = []
    for i, w in enumerate(tracker.w):
        idx = np.unravel_index(abs(grads[i]).argmax(), w.shape)
        value, eps = w[idx], 1.e-5
        w[idx] = value + eps
        above = tracker.gradient(q, p, f)[0]
        w[idx] = value - eps
        below = tracker.gradient(q, p, f)[0]
        w[idx] = value
        numeric, analytic = (above-below)/(2*eps), grads[i][idx]
        rows.append(dict(block=i, analytic=analytic, numeric=numeric,
                         error=abs(numeric-analytic), causal=True))
    pd.DataFrame(rows).to_csv(out / 'audit.csv', index=False)
    assert max(r['error'] for r in rows) < 1.e-6


def train(tmp, out, rep):
    with np.load(tmp / 'observations.npz') as z:
        assert set(z.files) == {'tag', 'past', 'scores'}
        tag, past, forecasts = z['tag'], z['past'], decode(z['scores'], load()[rep][1])
    if rep == 0:
        audit(tag, past, forecasts, out)
    net = Tracker(4350000 + rep)
    rng = np.random.default_rng(4360000 + rep)
    trace = []
    for epoch in range(20):
        lr = .003*(1-.85*epoch/19)
        losses = [net.update(tag[ix], past[ix], forecasts[ix], lr)
                  for ix in rng.permutation(len(tag)).reshape(-1, 256)]
        trace.append(np.mean(losses))
        np.savetxt(out / f'loss{rep}.txt', trace, fmt='%.12g')
        assert np.isfinite(trace[-1])
    net.save(out / f'tracker{rep}.npz')


if __name__ == '__main__':
    if len(sys.argv) == 2:
        prepare(Path(sys.argv[1]))
    else:
        train(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
