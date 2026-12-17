"""Independent diagnostic panels and exact finite communication bounds."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from world import COLORS, VIEWS, infer, signals, worlds, best, group

PAIRS = tuple(product(COLORS, repeat=2))
MAPS = tuple(permutations(COLORS))


def access():
    # These are conditional ceilings. Panel membership is known here and only here.
    for modes in ("N", "B", "HN", "SH", "NB", "SVHPN", "SVHPNB"):
        rows = worlds(modes)
        for view in VIEWS:
            for look in (0, 1):
                def key(s):
                    pre, post = signals(s, view)
                    return pre + (post if look else ())
                yield dict(panel=modes, view=view, forced_look=look,
                           mode_accuracy=infer(rows, key, lambda s:s.mode),
                           world=infer(rows, key, lambda s:s.target),
                           reader=infer(rows, key, lambda s:s.mem),
                           joint=infer(rows, key, lambda s:(s.target, s.mem)))


def record_effect():
    """H vs N with a free view of W,M. Restore uses an opaque old record."""
    rows = worlds("HN")
    for label, obs in (("contents", lambda s:(s.live, s.mem)),
                       ("contents_record", lambda s:(s.live, s.mem, s.old))):
        buckets = group(rows, obs)
        gain = sum(best(g)[0] for g in buckets.values())
        yield dict(view=label, cause=infer(rows, obs, lambda s:s.mode),
                   reward=F(gain, 200*len(rows)), contexts=len(buckets))


def frontier():
    """Search all nonempty deterministic response codebooks. No channel side information."""
    # A fixed late permutation can be undone without loss. A word decodes to
    # one canonical world answer and one canonical reader answer.
    reached = []
    for a, b in PAIRS:
        reached.append(sum(1 << i for i, (w,m) in enumerate(PAIRS) if a==w or b==m))
    for size in range(1, 17):
        best_hits = -1
        best_code = ()
        ties = examined = 0
        for code in combinations(range(16), size):
            examined += 1
            cover = 0
            for j in code:
                cover |= reached[j]
            # Every covered pair gives one hit, every exact pair one extra.
            hits = cover.bit_count() + size
            if hits > best_hits:
                best_hits, best_code, ties = hits, code, 1
            elif hits == best_hits:
                ties += 1
        # Independent explicit nearest-word encode / late decode of one witness.
        codebook = [PAIRS[i] for i in best_code]
        correct = [0, 0]
        for w, m in PAIRS:
            a,b = max(codebook, key=lambda x:(x[0]==w)+(x[1]==m))
            for pi in MAPS:
                correct[0] += pi[a] == pi[w]
                correct[1] += pi[b] == pi[m]
        if sum(correct) != best_hits*len(MAPS):
            raise ValueError("invalid witness")
        denom = len(PAIRS)*len(MAPS)
        formula = 16 + size - max(4-size,0)**2
        yield dict(messages=size, codebooks=examined, optimal=tie_int(ties),
                   hits=best_hits, formula_hits=formula, possible=32, accuracy=F(best_hits,32),
                   witness_world=F(correct[0],denom), witness_reader=F(correct[1],denom),
                   witness=" ".join(str(a)+str(b) for a,b in codebook))


def tie_int(n):
    if n < 1:
        raise ValueError("no optimum")
    return n


def delayed_controls():
    # Unlimited decoder for each specified message. Compare a single copy, a
    # mismatch flag and a literal two-value buffer. The query is fair and late.
    for label, fn in (
        ("constant", lambda w,m:0),
        ("world", lambda w,m:w),
        ("memory", lambda w,m:m),
        ("agreement", lambda w,m:w==m),
        ("world_match", lambda w,m:(w,w==m)),
        ("memory_match", lambda w,m:(m,w==m)),
        ("unordered", lambda w,m:tuple(sorted((w,m)))),
        ("two_copies", lambda w,m:(w,m)),
    ):
        obs = lambda pair:fn(*pair)
        a = infer(PAIRS,obs,lambda p:p[0])
        b = infer(PAIRS,obs,lambda p:p[1])
        yield dict(model=label, messages=len(set(map(obs,PAIRS))), world=a, reader=b, accuracy=(a+b)/2)


def buffer_control():
    # W and M themselves are never clamped. Only a downstream copy is changed.
    # Z duplicates M but is disconnected from both decisions.
    for op in ("intact", "set_R", "set_Q", "erase_R", "erase_Q", "set_Z"):
        n = 0
        hit = Counter()
        for (w,m),pi in product(PAIRS, MAPS):
            for j in (1,2,3):
                q,r,z = w,m,m
                if op == "set_R":
                    r = (m+j)%4
                if op == "set_Q":
                    q = (w+j)%4
                if op == "set_Z":
                    z = (m+j)%4
                if op == "erase_Q":
                    q = 0
                if op == "erase_R":
                    r = 0
                a,b = pi[q],pi[r]
                hit["world"] += a == pi[w]
                hit["reader"] += b == pi[m]
                hit["follows_Q_write"] += a == pi[(w+j)%4]
                hit["follows_R_write"] += b == pi[(m+j)%4]
                hit["Z_decodes_M"] += z == m
                n += 1
        yield dict(edit=op, cases=n, **{key:F(v,n) for key,v in hit.items()})


def support():
    """A learnability witness. Fit indistinguishable truth tables on aligned states."""
    for cohort, select in (("aligned",lambda w,m:w==m),("conflict",lambda w,m:w!=m)):
        # Evaluate exhaustive action-reward signatures for the real and alternative reader.
        pairs=[(w,m) for w,m in PAIRS if select(w,m)]
        for name, mapping in (("stored",lambda w,m:m),("world",lambda w,m:w)):
            same = matches = 0
            for (w,m),pi in product(pairs, MAPS):
                target = pi[m]
                pred = pi[mapping(w,m)]
                matches += target == pred
                same += int(tuple(a==target for a in COLORS)==tuple(a==pred for a in COLORS))
            n = len(pairs)*len(MAPS)
            yield dict(cohort=cohort, rule=name, cases=n, correct=F(matches,n),
                       identical_payoff_vector=F(same,n))


def pressure():
    """Diagnostic subtask, old record known. Current memory is either of two fresh values."""
    # An agent has the exact world history on N. An optional one-symbol
    # state distinguishes neither alternative. A content bit distinguishes both.
    rows = worlds("N")
    for access_type, key in (("history",lambda s:(s.past,s.old,s.live)),
                             ("match",lambda s:(s.past,s.old,s.live,s.mem==s.live)),
                             ("one_bit",lambda s:(s.past,s.old,s.live,
                                      s.mem==min(set(COLORS)-{s.past,s.old}))),
                             ("memory",lambda s:(s.past,s.old,s.live,s.mem))):
        yield dict(view=access_type, reader=infer(rows,key,lambda s:s.mem))
