"""Fresh HCWM 2.3 lives with published, frozen checkpoints and separate ranking controls."""
import hashlib
import io
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import subprocess
import sys
import zipfile

import numpy as np
import pandas as pd

from data import WORLDS, encode, read
from evaluate import live, predict, screen


def checkpoints(i):
    left = i - i % 2
    with zipfile.ZipFile(f'results/models_{left:02d}_{left + 1:02d}.zip') as archive:
        raw = archive.read(f'model{i:02d}.npz')
    with np.load(io.BytesIO(raw), allow_pickle=False) as arrays:
        saved_i, target = map(int, arrays['index'])
        assert saved_i == i
        nets = {w: [arrays[f'{w}_{k}'] for k in range(4)] for w in WORLDS}
    training = pd.read_csv('results/training.csv', keep_default_na=False)
    decision = pd.read_csv('results/decisions.csv', keep_default_na=False)
    row = decision[decision.seed == i].set_index('world')
    hashes = training[training.seed == i].set_index(['world', 'arm']).weights_hash
    assert hashes['null', 'core'] == hashes['missing', 'core'] == hashes['joint', 'core']
    for w, net in nets.items():
        digest = hashlib.sha256(b''.join(a.tobytes() for a in net)).hexdigest()
        assert digest == hashes[w, row.loc[w, 'deployed']]
    return nets, row, target


def rank_controls(z, core, target, seed):
    """No refit or deployment. Only the final candidate values enter screen()."""
    rng = np.random.default_rng(seed + 120)
    echo = (target + rng.integers(1, 8)) % 8
    # The echo contains only past observations. It has no access to the query outcome.
    total = z.e[:, :12].sum(axis=1)
    previous = np.minimum(3, total)
    original = z.x[:, :, 12].copy()
    keep = rng.random(len(previous)) < .5
    noise = rng.integers(4, size=len(previous))
    weak = np.where(keep, original[target], noise)
    # Controls for the unequal frequencies of the clipped history counts.
    shuffled = previous.copy()
    balanced = previous.copy()
    for half in np.split(np.arange(len(total)), 2):
        for ab in range(16):
            ix = half[z.core[half, 12] == ab]
            assert len(ix) >= 4
            shuffled[ix] = rng.permutation(previous[ix])
            order = ix[np.argsort(total[ix] + rng.random(len(ix)))]
            balanced[order] = 4 * np.arange(len(order)) // len(order)
            assert np.array_equal(np.sort(shuffled[ix]), np.sort(previous[ix]))
    rows = []
    for label, signal, distractor in [('clean', original[target], None),
                                       ('noisy', weak, None),
                                       ('noisy_echo', weak, previous),
                                       ('noisy_shuffled', weak, shuffled),
                                       ('noisy_balanced', weak, balanced),
                                       ('echo_only', noise, previous)]:
        z.x[:, :, 12] = original
        z.x[target, :, 12] = signal
        if distractor is not None:
            z.x[echo, :, 12] = distractor
        scores, _, count = screen(z, core)
        pick = int(scores.argmax())
        rows.append(dict(setting=label, target=target if label != 'echo_only' else -1,
                         echo=int(echo) if distractor is not None else -1, residual=pick, counts=count,
                         best_score=scores[pick], screen=int(scores[pick] > 3.5)))
    z.x[:, :, 12] = original
    return rows


def rollout(job):
    i, work = job
    nets, decisions, target = checkpoints(i)
    seed = 93000000 + i * 1000
    tmp = work / f'{i}.bin'
    with tmp.open('wb') as out:
        subprocess.run([work / 'scenes', str(seed)], check=True, stdout=out)
    scenes, u, b, cpp = read(tmp, seed)
    tmp.unlink()
    # Keep original scene order for the observations. Fitting and validation are unused.
    rows = []
    for world in WORLDS:
        obs = encode(scenes, seed + 101, world, target)
        arm = decisions.loc[world, 'deployed']
        pick = int(decisions.loc[world, 'pick'])
        assert arm == ('candidate' if world in ('missing', 'joint') else 'core')
        if arm == 'candidate':
            assert target == pick
        if world == 'known':
            for col, name in enumerate(('bayes', 'cycle', 'accept')):
                steps, _ = live(obs['live'], u, b, 1., name)
                assert np.array_equal(steps, cpp[:, 0, col])
        steps, bought = live(obs['live'], u, b, 1., arm, nets[world], pick)
        assert len(steps) == 1024 and steps.min() >= 1 and steps.max() <= 96
        switch = predict(obs['switch'], nets[world], arm, pick)[0]
        matched = predict(obs['matched'], nets[world], arm, pick)[0]
        rows.append(dict(checkpoint=i, scene_seed=seed, world=world, life=steps.mean(),
                         life_at_cap=(steps == 96).mean(), healthy_buy=bought, switch=switch,
                         matched=matched, bayes=cpp[:, 0, 0].mean(dtype=np.float64)))
        if world == 'joint':
            rank = rank_controls(obs['screen'], nets['null'], target, seed)
        del obs
    assert rows[-1]['matched'] == 0
    for r in rows:
        # All three conditions without observable delay in A,B share one core
        # and identical input histories before admitting a candidate.
        if r['world'] in ('missing', 'joint'):
            r['gain'] = r['life'] - rows[-1]['life']
    return rows, [dict(checkpoint=i, scene_seed=seed, **r) for r in rank]


def main(work, out, jobs):
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(rollout, [(i, work) for i in range(32)]))
    metrics = pd.DataFrame([row for block, _ in results for row in block])
    ranks = pd.DataFrame([row for _, block in results for row in block])
    assert len(metrics) == 128 and len(ranks) == 192
    assert not metrics.duplicated(['checkpoint', 'world']).any()
    assert not ranks.duplicated(['checkpoint', 'setting']).any()
    ids = np.random.default_rng(93231).integers(32, size=(20000, 32))
    summary = []
    for world, group in metrics.groupby('world', sort=False):
        for metric in ['life', 'life_at_cap', 'healthy_buy', 'switch', 'matched', 'bayes', 'gain']:
            x = group[metric].dropna().to_numpy()
            if len(x):
                assert len(x) == 32 and np.isfinite(x).all()
                lo, hi = np.percentile(x[ids].mean(axis=1), [2.5, 97.5])
                summary.append(dict(world=world, metric=metric, mean=x.mean(), lo=lo, hi=hi))
    ranking = []
    for label, q in ranks.groupby('setting', sort=False):
        assert len(q) == 32
        for method in ['residual', 'counts']:
            ranking.append(dict(setting=label, method=method,
                                target_hits=(q[method] == q.target).sum() if (q.target >= 0).all() else None,
                                echo_picks=(q[method] == q.echo).sum() if (q.echo >= 0).all() else None))
    for name, tab in [('lives', metrics), ('ranking', ranks), ('summary', pd.DataFrame(summary)),
                      ('ranking_summary', pd.DataFrame(ranking))]:
        tab.to_csv(out / (name + '.csv'), index=False, float_format='%.10g')
        if name.endswith('summary'):
            print(tab.to_string(index=False))


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
