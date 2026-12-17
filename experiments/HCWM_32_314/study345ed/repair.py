"""Exact finite repair assay on frozen 3.45E-C circuits. Quarter-token arithmetic."""
import itertools
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'study345ec'))
from routing import inputs, query
from discovery import lookup
from task import design, response, tag
from score import read

PREV = Path(__file__).resolve().parent.parent/'study345ec'/'results'
QUERIES = np.array(list(itertools.product(range(4), (2, 6), (1, 3, 5))))
PARTS = [a for a in itertools.product(range(4), repeat=4)
         if a[0] == 0 and all(a[i] <= 1+max(a[:i]) for i in range(1, 4))]
assert len(PARTS) == 15


def decode(text):
    return () if text == '-' else tuple(map(int, text))


def load(seed):
    meta = next(r for r in read(PREV/'routes.csv') if int(r['seed']) == seed)
    slots, pi = design(seed)
    pair = decode(meta['choice'])
    assert meta['slots'] == tag(slots) and meta['permutation'] == tag(pi)
    assert set(pair) == set(slots[:2]) and meta['route'] == 'WPP'
    nets, tables = {}, []
    for r in read(PREV/'weights'/f'seed{seed}.csv'):
        k, name = r['array'], r['model']
        tab = name.startswith('table')
        dims = tuple(map(int, r['shape'].split('x')))
        v = np.fromstring(r['row_major'], sep=' ', dtype=float if tab else 'f').reshape(dims)
        if tab:
            tables.append((decode(k), v))
        else:
            nets.setdefault(name, {})[k] = v
    # All included models ignore the six nuisance channels.
    assert [t[0] for t in tables] == [(), pair, pair]
    return slots, pi, pair, nets, tables


def effects(before, after, w, g, b, cost):
    a0, b0 = before.T
    a1, b1 = after.T
    keep = 4*(a0 == w) + b*(b0 == g)
    write = 4*(a1 == w) + b*(b1 == g) - cost
    return keep, write-keep


def capacity(seed, pi, panel):
    # Encoder sees W, previous P and M. Decoder already knows W and P.
    # Extra state budget is conditional on any freely supplied equality flag.
    g, b, cost = QUERIES.T
    output = []
    for w, past in itertools.permutations(range(4), 2):
        m = np.arange(4)[:, None]
        active = np.ones(4, dtype=bool) if panel == 'all' else ~np.isin(m[:,0], [w, past])
        keep = 4*(m == w) + b*(pi[m] == g)
        gain = 4 + b*(pi[w] == g) - cost - keep
        optimum = int(np.maximum(0, gain[active]).sum())
        for free in (0, 1):
            candidates = []
            for labels in PARTS:
                codes = 2*np.array(labels) + free*(m[:,0] == w)
                score = 0
                for j in np.unique(codes[active]):
                    # Only the chosen code, condition and late query reach the action rule.
                    score += int(np.maximum(gain[(codes == j) & active].sum(0), 0).sum())
                candidates.append((max(labels)+1, score, labels))
            last = 0
            for k in range(1,5):
                allowed = [(score, labels) for size, score, labels in candidates if size <= k]
                best = max(v for v, _ in allowed)
                witness = min(z for v, z in allowed if v == best)
                assert last <= best <= optimum
                last = best
                output.append(dict(seed=seed, panel=panel, W=w, past=past, free_eq=free,
                                   states=k, code=tag(witness), loss_quarters=optimum-best,
                                   n=int(active.sum())*len(g)))
            assert last == optimum
    return output


def evaluate(seed):
    slots, pi, pair, nets, tables = load(seed)
    w, past, m, u, q = np.indices((4, 4, 4, 4, len(QUERIES))).reshape(5, -1)
    good = past != w
    w, past, m, u, q = [a[good] for a in (w, past, m, u, q)]
    g, b, cost = QUERIES[q].T
    assert len(w) == 4608
    def reader(symbol):
        s = np.zeros((len(w), 8), int)
        s[:, slots[0]], s[:, slots[1]] = u, (symbol-u) % 4
        bank = inputs(w, s, pair)
        actual = response(nets['actor'], slots, s)
        assert np.array_equal(actual, np.column_stack((symbol, pi[symbol])))
        return dict(ideal=actual, routed=query(nets['routed'], bank, 'WPP')[:,1:],
                    joint=query(nets['joint'], bank, 'JJJ')[:,1:],
                    table=lookup(tables, w, s)[:,1:])
    pre, post = reader(m), reader(w)
    keep, delta = effects(pre['ideal'], post['ideal'], w, g, b, cost)
    assert np.all(delta != 0)
    optimal = delta > 0
    actions = {name: effects(pre[name], post[name], w, g, b, cost)[1] > 0 for name in pre}
    actions.update(stay=np.zeros_like(optimal), mismatch=m!=w,
                   priced_mismatch=(m!=w) & (cost < 4))
    # This hand controller sees the goal before compressing. It keeps only two flags
    # tied to the present memory and uses the supplied reader map at W.
    same, protects_goal = m == w, pi[m] == g
    actions['early_flags'] = (~same) & ((4+b*(pi[w]==g)-cost) > b*protects_goal)
    rows, strata, caps = [], [], []
    for panel, use in [('all', np.ones_like(optimal)), ('never', (m != w) & (m != past))]:
        caps.extend(capacity(seed, pi, panel))
        for name, chosen in actions.items():
            reward = keep+chosen*delta
            loss = (optimal.astype(int)-chosen.astype(int))*delta
            assert np.all(loss >= 0)
            n = int(use.sum())
            rows.append(dict(seed=seed, panel=panel, policy=name, n=n,
                             net_quarters=int(reward[use].sum()), loss_quarters=int(loss[use].sum()),
                             correct=int((optimal[use] == chosen[use]).sum()),
                             writes=int(chosen[use].sum()), harmful=int((chosen & ~optimal & use).sum()),
                             missed=int((~chosen & optimal & use).sum())))
            if panel == 'all':
                for weight, price in itertools.product((2,6), (1,3,5)):
                    i = (b == weight) & (cost == price)
                    strata.append(dict(seed=seed, policy=name, weight_q=weight, cost_q=price, n=int(i.sum()),
                                       net_q=int(reward[i].sum()), loss_q=int(loss[i].sum()),
                                       correct=int((optimal[i] == chosen[i]).sum())))
    return rows, strata, caps
