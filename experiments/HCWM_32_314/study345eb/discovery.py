"""Select candidate inputs from reward residuals. No experimenter state here."""
import numpy as np
from task import SINGLES, PAIRS, POOL, tag, encode
from network import forward


def code(w, s, mask):
    if not mask:
        return w, 4
    key = s[:, mask[0]]
    if len(mask) == 2:
        key = key*4+s[:, mask[1]]
    return key, 4**len(mask)


def means(index, x, n):
    count = np.bincount(index, minlength=n)
    return np.bincount(index, weights=x, minlength=n)/np.maximum(count, 1)


def centered(data, p):
    w, s, q, a, y = data
    ctx = (3*w+q)*4+a
    e = y.astype(float)
    if p is not None:
        e -= forward(p, encode(w, s, ()), q)[2][np.arange(len(q)), a]
    return w, s, ctx, e-means(ctx, e, 48)[ctx]


def screen(splits, p):
    # Cross-fit a categorical interaction score, then open validation once.
    def rank(net):
        one, two = [centered(split, net) for split in splits[:2]]
        scores, corrections = {}, {}
        for mask in POOL:
            w, s, ctx, err = one
            key, k = code(w, s, mask)
            corr = means(ctx*k+key, err, 48*k)
            w, s, ctx, err = two
            idx = ctx*k+code(w, s, mask)[0]
            scores[mask] = round(float(np.mean(corr[idx]*err)), 10)
            corrections[mask] = corr
        return scores, corrections
    scores, corrections = rank(p)
    raw, _ = rank(None)
    best1 = max(SINGLES, key=scores.get)
    best2 = max(PAIRS, key=scores.get)
    top = best1 if scores[best1] >= .01 else best2
    w, s, ctx, err = centered(splits[2], p)
    key, k = code(w, s, top)
    delta = corrections[top][ctx*k+key]
    gain = float(np.mean(err**2 - (err-delta)**2))
    accept = scores[top] >= .01 and gain >= .01
    chosen = top if accept else ()
    return chosen, dict(best1=tag(best1), s1=scores[best1], best2=tag(best2),
                        s2=scores[best2], confirm=gain, choice=tag(chosen),
                        raw_equivalent=int(scores == raw)), scores


def table(fit, valid):
    # Per query, fit reward tables for W and for every telemetry singleton/pair.
    # Choose by validation Brier risk on the executed button only.
    score, tables = [], []
    for mask in [()] + POOL:
        w, s, q, a, y = fit
        key, n = code(w, s, mask)
        probs = means((q*n+key)*4+a, y, 3*n*4).reshape(3, n, 4)
        w, s, q, a, y = valid
        key, n = code(w, s, mask)
        loss = (y-probs[q, key, a])**2
        score.append(means(q, loss, 3))
        tables.append((mask, probs))
    return [(tables[i][0], tables[i][1][j]) for j, i in enumerate(np.argmin(score, axis=0))]


def lookup(fitted, w, s):
    return np.column_stack([t[code(w, s, mask)[0]].argmax(1) for mask, t in fitted])
