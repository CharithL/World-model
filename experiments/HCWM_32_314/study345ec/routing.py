"""Compare training with a shared source, learned question routes and scrambled routes."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'study345eb'))
from network import initial, fit, forward
from discovery import screen, table, lookup, code, means
from task import actor, tag, design, sample, probes, encode, measure
from train import export

JOINT = ('J', 'J', 'J')


def routes(pair, train, valid):
    """Predict validation payoffs with W, P (admitted channels) or J (both)."""
    if not pair:
        return ('W',)*3, np.full((3, 3), -1.)
    def key(data, kind):
        w, s, q, a, y = data
        c, n = code(w, s, pair)
        if kind == 'W':
            return w, 4
        if kind == 'P':
            return c, n
        return w*n+c, 4*n
    losses = []
    for source in ('W', 'P', 'J'):
        k, n = key(train, source)
        _, _, q, a, y = train
        p = means((q*n+k)*4+a, y, n*12)
        k, n = key(valid, source)
        _, _, q, a, y = valid
        losses.append(means(q, (y-p[(q*n+k)*4+a])**2, 3))
    losses = np.array(losses)
    return tuple('WPJ'[j] for j in np.argmin(losses, axis=0)), losses


def inputs(w, s, pair):
    joint = encode(w, s, pair)
    world, private = joint.copy(), joint.copy()
    world[:, 4:] = 0
    private[:, :4] = 0
    return dict(W=world, P=private, J=joint)


def select(bank, route, q):
    # Training shortcut. Unchosen states have zero gradient. Evaluation
    # explicitly computes all first-step states before receiving the cue.
    x = np.empty_like(bank['J'])
    for j, src in enumerate(route):
        x[q == j] = bank[src][q == j]
    return x


def query(p, bank, route):
    hidden = {name: np.tanh(x @ p['X'] + p['b']) for name, x in bank.items()}
    answers = []
    for q, src in enumerate(route):
        z = np.tanh(hidden[src] @ p['R'] + p['C'][q] + p['b'])
        logits = z @ p['O'] + p['d']
        prob = 1 / (1 + np.exp(-np.clip(logits, -60, 60)))
        answers.append(prob.argmax(axis=1))
    return np.column_stack(answers)


def assess(seed, pair, route, nets, tab):
    slots, pi = design(seed)
    m, scenes, truth = probes(seed, slots, nets['actor'])
    assert len(m) == 4096
    shifted = route[1:]+route[:1]
    policies = dict(joint=('joint', JOINT), routed=('routed', route), sham=('sham', shifted),
                    joint_cut=('joint', route), routed_mix=('routed', JOINT))
    pred = {k: {} for k in [*policies, 'table', 'copy_A']}
    for kind, (w, s) in scenes.items():
        bank = inputs(w, s, pair)
        for name, (which, r) in policies.items():
            pred[name][kind] = query(nets[which], bank, r)
        pred['table'][kind] = lookup(tab, w, s)
        pred['copy_A'][kind] = truth[kind][:, [0, 1, 1]]
    return [dict(seed=seed, model=k, **measure(v, truth, m)) for k, v in pred.items()]


def one(args):
    seed, out = args
    slots, pi = design(seed)
    frozen = actor(seed, pi)
    train = sample(seed, 10, slots, frozen)
    splits = [sample(seed, i, slots, frozen) for i in (11, 12, 13)]
    w, s, q, a, y = train
    base = fit(initial(seed, 3, 36, 3), encode(w, s, ()), q, a, y, 400, seed, 4)
    pair, check, scores = screen(splits, base)
    route, risks = routes(pair, train, splits[2])
    tab = table(train, splits[2])
    nets = dict(actor=frozen, base=base)
    bank = inputs(w, s, pair)
    for model, path in [('joint', JOINT), ('routed', route), ('sham', route[1:]+route[:1])]:
        x = select(bank, path, q)
        p = fit(base, x, q, a, y, 1400, seed, 5)
        nets[model] = p
        # Ensure the shortcut reproduces explicit pre-cue computation.
        explicit = query(p, bank, path)[np.arange(len(q)), q]
        direct = forward(p, x, q)[2].argmax(1)
        assert np.array_equal(explicit, direct)
    export(Path(out)/'weights'/f'seed{seed}.csv', {k: ((), v) for k, v in nets.items()}, tab)
    pair0 = tuple(sorted(map(int, slots[:2])))
    record = dict(seed=seed, slots=tag(slots), permutation=tag(pi), truth=tag(pair0),
                  **check, route=''.join(route), match=int(pair == pair0 and route == tuple('WPP')),
                  **{src+str(j): risks[i, j] for i, src in enumerate('WPJ') for j in range(3)})
    candidates = dict(seed=seed, **{'s'+tag(k): v for k, v in scores.items()})
    return record, candidates, assess(seed, pair, route, nets, tab)
