"""All trace columns are predictions made before receiving the response at that column."""
import numpy as np
from study331.episodes import FIRST, LAST, TEST, T


def last_match(tag, past, forecasts):
    match = ((np.where(forecasts > 0, 1., -1.) == past[:, :, None]).all(3))
    decisive = match.sum(2) == 1
    saved = np.zeros(len(tag))
    sign = np.zeros(len(tag))
    logit = np.zeros(len(tag))
    follow, stay, blend = [np.empty_like(tag) for _ in range(3)]
    for t in range(T+1):
        a = saved * sign * tag[:, t]
        follow[:, t], stay[:, t] = a, saved
        blend[:, t] = .5*(a+saved) + .5*np.tanh(logit)*(a-saved)
        if t < T:
            mask = decisive[:, t]
            winner = np.where(match[:, t, 0], 1., -1.)
            # Credit the previous prediction only after observing the current match.
            logit[mask] = (.8*logit + .5*winner*(a-saved))[mask]
            saved[mask] = winner[mask]
            sign[mask] = tag[mask, t]
    return dict(follow=follow, stay=stay, blend=blend, blend_hard=np.sign(blend)), decisive


def filter_known_laws(tag, past, response):
    # Posterior axes are (episode, whether already changed, current regime, current route).
    # Neither the true route nor the realized change (including its existence) is supplied.
    n = len(tag)
    p = np.zeros((n, 2, 2, 2))
    p[:, 0] = .25
    out = np.zeros_like(tag, dtype=float)
    fast, slow = TEST
    body = np.array([fast, slow])[None, None, :, None]
    sensor = np.array([slow, fast])[None, None, :, None]
    matches = (response == past[:, :, None, :]).all(3)
    for t in range(T+1):
        if t:
            if FIRST <= t <= LAST:
                # 1/2 stable, 1/2 uniform over the eligible transition indices.
                hazard = 1. / (2*(LAST-FIRST+1) - (t-FIRST))
                p[:, 1] += hazard*p[:, 0, ::-1]
                p[:, 0] *= 1.-hazard
            changed = (tag[:, t] != tag[:, t-1])[:, None, None, None]
            same = (1-body)*np.where(changed, sensor, 1-sensor)
            flip = body*np.where(changed, 1-sensor, sensor)
            p = same*p + flip*p[..., ::-1]
        p /= p.sum((1, 2, 3), keepdims=True)
        out[:, t] = (p[..., 0] - p[..., 1]).sum((1, 2))
        if t < T:
            p *= matches[:, t, None, None, :]
            norm = p.sum((1, 2, 3), keepdims=True)
            assert (norm > 0).all()
            p /= norm
    assert np.isfinite(out).all() and np.max(abs(out)) < 1.000001
    return out
