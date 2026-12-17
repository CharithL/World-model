"""Experimenter code. Only x, cue, button and observed payoff go to fit()."""
from itertools import combinations, product
import numpy as np
from network import I4, rng, initial, fit, forward

SINGLES = [(i,) for i in range(8)]
PAIRS = list(combinations(range(8), 2))
POOL = SINGLES + PAIRS


def tag(pair):
    return ''.join(map(str, pair)) or '-'


def design(seed):
    g = rng(seed, 0)
    slots = g.permutation(8)
    pi = g.permutation(4)
    while np.any(pi == np.arange(4)):
        pi = g.permutation(4)
    return slots, pi


def actor(seed, pi):
    u, v, q, a = np.indices((4, 4, 2, 4)).reshape(4, -1)
    m = (u+v) % 4
    y = (a == np.where(q == 0, m, pi[m])).astype('f')
    x = np.hstack((I4[u], I4[v]))
    p = fit(initial(seed, 1, 8, 2), x, q, a, y, 800, seed, 2)
    return p


def response(p, slots, s):
    # Both readers use the actual frozen first stage, including its mistakes.
    x = I4[s[:, slots[:2]]].reshape(len(s), 8)
    return np.column_stack([forward(p, x, np.full(len(x), j))[2].argmax(1)
                            for j in range(2)])


def encode(w, s, mask):
    data = np.zeros((len(w), 9, 4), 'f')
    data[:, 0] = I4[w]
    for j in mask:
        data[:, j+1] = I4[s[:, j]]
    return data.reshape(len(w), -1)


def scene(slots, g, w, m, u):
    s = g.integers(4, size=(len(w), 8))
    s[:, slots[0]], s[:, slots[1]] = u, (m-u) % 4
    return s


def sample(seed, role, slots, p, aligned=False):
    # Train excludes d=3 on world, d=1 on A, d=2 on B.
    g = rng(seed, role)
    q, w, m, u, a, _ = np.indices((3, 4, 4, 4, 4, 12)).reshape(6, -1)
    take = (m == w) if aligned else ((m-w) % 4 != (q+2) % 3+1)
    i = g.permutation(np.flatnonzero(take))
    q, w, m, u, a = [z[i] for z in (q, w, m, u, a)]
    s = scene(slots, g, w, m, u)
    target = np.column_stack((w, response(p, slots, s)))[np.arange(len(q)), q]
    y = (target == a).astype('f')
    return w, s, q, a, y


def off(data, seed, role):
    # Conditional shuffle within W, query and button preserves every C1 payoff histogram.
    w, s, q, a, y = data
    ctx = (4*w+q)*4+a
    g = rng(seed, role)
    clean = np.empty_like(y)
    for c in np.unique(ctx):
        i = np.flatnonzero(ctx == c)
        clean[i] = y[g.permutation(i)]
        assert clean[i].sum() == y[i].sum()
    return w, s, q, a, clean


def probes(seed, slots, p):
    w, m, u, _ = np.indices((4, 4, 4, 64)).reshape(4, -1)
    s = scene(slots, rng(seed, 40), w, m, u)
    variants = {'base': (w, s), 'world': ((w+1) % 4, s)}
    for kind, deltas in [('memory', (0, 1, 0)), ('rekey', (1, -1, 0)),
                         ('noise', (0, 0, 1))]:
        t = s.copy()
        t[:, slots[:3]] = (t[:, slots[:3]] + deltas) % 4
        variants[kind] = (w, t)
    truth = {k: np.column_stack((v, response(p, slots, t)))
             for k, (v, t) in variants.items()}
    return m, variants, truth


def predict(p, mask, w, s):
    x = encode(w, s, mask)
    return np.column_stack([forward(p, x, np.full(len(w), q))[2].argmax(1)
                            for q in range(3)])


def measure(pred, truth, m):
    b, t = pred['base'], truth['base']
    d = (m-t[:, 0]) % 4
    hit = b == t
    reader = hit[:, 1:]
    novel = d[:, None] == [1, 2]
    shifted = pred['memory'][:, 1:]
    target = truth['memory'][:, 1:]
    # Require correct answers at both ends AND a real change in the reader.
    track = reader & (shifted == target) & (target != t[:, 1:])
    world = pred['world']
    return dict(world=hit[:, 0].mean(), readers=reader.mean(),
                A=hit[:, 1].mean(), B=hit[:, 2].mean(),
                held=reader[novel].mean(), seen=reader[~novel].mean(),
                conflict=reader[d != 0].mean(), aligned=reader[d == 0].mean(),
                memory_track=track.mean(),
                world_leak=(pred['memory'][:, 0] != b[:, 0]).mean(),
                world_track=(hit[:, 0] & (world[:, 0] == truth['world'][:, 0])).mean(),
                reader_leak=(world[:, 1:] != b[:, 1:]).mean(),
                rekey_change=(pred['rekey'] != b).mean(),
                noise_change=(pred['noise'] != b).mean())
