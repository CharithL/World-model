"""Independent enumeration of the one-history distributions. No simulation."""
from math import comb, factorial, prod
from collections import defaultdict
from itertools import product


def enumerate_scores():
    # Nominal decimal parameters, independently of the C++ float implementation.
    p = tuple(.03 + .94 * q for q in (0, .26667, .53333, .8))
    q = .03 + .94 * .4
    acc = defaultdict(float)
    norm = 0
    for n0 in range(2, 9):
        for n1 in range(9 - n0):
            for n2 in range(13 - n0 - n1):
                n = (n0, n1, n2, 12 - n0 - n1 - n2)
                weight = factorial(12) // prod(map(factorial, n))
                norm += weight
                top = (0, 0, max(4 - n[3], 0), min(4, n[3]))
                mass = {}
                for k in product(*(range(min(4, b) + 1) for b in n)):
                    if sum(k) != 4:
                        continue
                    ways = prod(comb(b, a) for b, a in zip(n, k))
                    lik = prod(u**a * (1-u)**(b-a) for b, a, u in zip(n, k, p))
                    mass[k] = ways/comb(12, 4), ways*lik, lik
                z = sum(x[1] for x in mass.values())
                assert abs(sum(x[0] for x in mass.values()) - 1) < 1e-10
                for k, (pi, pm, lik) in mass.items():
                    # Each rule returns True for the retention remedy.
                    rules = dict(zero=k[0] == 0, one=k[1] == 0,
                                 short=k[0] + k[1] == 0, sorted=k == top,
                                 slope=3*sum(d*a for d,a in enumerate(k)) >
                                 sum(d*b for d,b in enumerate(n)),
                                 lr=lik > q**4 * (1-q)**8)
                    for cell, prob in (("original", float(k == top)), ("conditional", pm/z)):
                        # Equal branch weights, no abstentions. Total variation
                        # gives the optimal single-history classification net.
                        diff = prob - pi
                        acc[cell, "optimal"] += weight * max(0, diff)
                        for name, yes in rules.items():
                            acc[cell, name] += weight * diff * yes
    ans = {k: v/norm for k, v in acc.items()}
    assert abs(ans["original", "sorted"] - ans["original", "optimal"]) < 1e-12
    for name, ds in (("zero", [0]), ("one", [1]), ("short", [0, 1])):
        # Probability of no such error under memory minus that under input.
        ans["stationary", name] = (1 - sum(p[d] for d in ds)/4)**12 - (1 - q*len(ds)/4)**12
    return ans
