"""Finite scenes and a two-stage decision problem. All prices are integer ticks."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import permutations, product

COLORS = tuple(range(4))
TICK = 200
PRICES = (0, 20, 110, 115, 118, 120, 140)
PANELS = {"core": "SVHPN", "joint": "SVHPNB", "resample": "F"}
VIEWS = ("full", "history", "match", "no_record", "world", "informed")
OPS = ("keep", "restore", "capture")
COST = dict(zip(OPS, (0, 10, 40)))
ACTIONS = tuple(product(COLORS, COLORS, OPS))
HIDDEN = -1


@dataclass(frozen=True)
class Scene:
    mode: str
    past: int
    old: int
    live: int
    mem: int
    cue: int
    resample: bool
    target: int


def scenes(mode):
    for p, o, x, y in permutations(COLORS):
        for z in COLORS:
            live = x if mode in "VHB" else o
            mem = dict(S=o, V=x, H=o, P=p, N=x, B=y, F=o)[mode]
            yield Scene(mode, p, o, live, mem, x if mode == "V" else HIDDEN,
                        mode == "F", z if mode == "F" else live)


def worlds(modes):
    return [s for mode in modes for s in scenes(mode)]


def signals(s, view):
    """Return pre-choice data and the increment available ONLY for a paid look."""
    shared = (int(s.resample), s.cue)
    public = shared + (s.past, s.old)
    peek = (s.live,)
    if view == "full":
        return public + (s.mem,), peek
    if view == "history":
        return public, peek
    if view == "match":
        return public + (int(s.mem == s.old),), peek + (int(s.mem == s.live),)
    if view == "no_record":
        return shared + (s.mem,), peek
    if view == "world":
        return shared, peek
    if view == "informed":
        return public + (s.mem, s.live), peek
    raise ValueError(view)


def reward(s, action):
    a, b, op = action
    final = {"keep": s.mem, "restore": s.old, "capture": s.live}[op]
    return TICK * ((a == s.target) + (b == s.mem) + (final == s.live)) - COST[op]


def group(rows, key):
    out = defaultdict(list)
    for s in rows:
        out[key(s)].append(s)
    return out


def best(rows):
    """Analytic solution using only sufficient counts. First action wins ties."""
    n = len(rows)
    a = Counter(s.target for s in rows)
    b = Counter(s.mem for s in rows)
    w = max(COLORS, key=lambda k: a[k])
    m = max(COLORS, key=lambda k: b[k])
    maint = {"keep": TICK * sum(s.mem == s.live for s in rows),
             "restore": TICK * sum(s.old == s.live for s in rows) - 10*n,
             "capture": 160*n}
    op = max(OPS, key=maint.get)
    return TICK*(a[w]+b[m])+maint[op], (w, m, op)


def direct(rows):
    """Saturated action-value control. Only total payoff is required per action."""
    scores = {a: sum(reward(s, a) for s in rows) for a in ACTIONS}
    act = max(ACTIONS, key=scores.get)
    return scores[act], act


def solve(rows, view, terminal=best):
    """One record per information set. Money is a sum of ticks across its atoms."""
    counts = group(rows, lambda s: signals(s, view)[0])
    table = {}
    for pre, bucket in counts.items():
        stop, plain = terminal(bucket)
        buy = 0
        answers = {}
        for post, subset in group(bucket, lambda s: signals(s, view)[1]).items():
            value, action = terminal(subset)
            buy += value
            answers[post] = action
        table[pre] = (len(bucket), stop, buy, plain, answers)
    return table


def policy(table, view, fee):
    def choose(s):
        pre, peek = signals(s, view)
        n, stop, buy, plain, answers = table[pre]
        # peek is neither a key nor a term in the acquisition decision.
        if buy - fee*n > stop:
            return True, answers[peek]
        return False, plain
    return choose


def value(table, fee):
    n = sum(item[0] for item in table.values())
    return F(sum(max(stop, buy-fee*k) for k, stop, buy, _, _ in table.values()), n*TICK)


def wire(panel, fee, pre, reveal):
    """Handwritten first-order rule, no scene label. reveal() is called only on purchase."""
    physical, seen, past, old, m = pre
    if physical:
        return False, (0, m, "keep")
    if seen != HIDDEN:
        return False, (seen, m, "keep")
    if m == old:
        threshold = 120
        if fee >= threshold:
            return False, (old, m, "capture")
    elif panel == "joint" and m != past:
        threshold = 115
        if fee >= threshold:
            return False, (old, m, "capture")
    else:
        return False, (old, m, "restore")
    w = reveal()
    op = "keep" if m == w else "restore" if old == w else "capture"
    return True, (w, m, op)


def simple(panel, fee):
    def respond(s):
        pre, peek = signals(s, "full")
        return wire(panel, fee, pre, lambda: peek[0])
    return respond


def summary(rows, choose, fee):
    visits = Counter()
    total = 0
    for s in rows:
        paid, act = choose(s)
        a, b, op = act
        total += reward(s, act) - fee*paid
        visits["look"] += paid
        visits["world"] += a == s.target
        visits["reader"] += b == s.mem
        visits["aligned"] += {"keep": s.mem, "restore": s.old, "capture": s.live}[op] == s.live
        visits[op] += 1
    n = len(rows)
    rates = {k: F(visits[k], n) for k in ("look","world","reader","aligned",*OPS)}
    return dict(atoms=n, net=F(total, TICK*n), **rates)


def always(s):
    # Forced look and literal compare-and-copy rule.
    op = "keep" if s.mem == s.live else "restore" if s.old == s.live else "capture"
    return True, (s.live, s.mem, op)


def echo(s):
    return False, (s.mem, s.mem, "keep")


def infer(rows, key, label):
    groups = group(rows, key)
    hits = sum(max(Counter(label(s) for s in g).values()) for g in groups.values())
    return F(hits, len(rows))
