"""Paired counterfactuals, informative-event recovery and separate intervention choices."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from study325.data import I, N, accuracy, subset
from study326.study import channel_values, mix
from study328.policy import inputs, expand
from study328.study import base
from study330.study import load
from study331.controls import last_match, filter_known_laws
from study331.episodes import draw, HISTORY, STEPS, T
from study331.learner import Tracker, features, decode


def credit(pred, path):
    return .5 + .5*np.sign(pred)*(1-2*path)


def predict(net, tag, past, forecasts):
    # Bound working memory during evaluation. Each row is a separate lifetime.
    trace = np.empty_like(tag)
    for start in range(0, N, 512):
        s = slice(start, start+512)
        x = features(tag[s], past[s], forecasts[s])
        h, _ = net.stream(x, trace=True)
        trace[s] = net.query(h, tag[s])
    return trace


def interventions(net, tag, past, twin, forecasts, donor, live):
    result = {k: np.empty(N, 'f') for k in ('reset4', 'twin', 'twin4', 'random')}
    old = np.empty((N, 16), 'f')
    for start in range(0, N, 512):
        s = slice(start, start+512)
        x = features(tag[s], past[s], forecasts[s])
        other = features(tag[s], twin[s], forecasts[s])
        q = tag[s, -1]
        prefix = net.stream(other[:, :-4])
        result['reset4'][s] = net.query(net.stream(x[:, -4:]), q)
        result['twin'][s] = net.query(net.stream(other[:, -4:], prefix), q)
        result['twin4'][s] = net.query(net.stream(x[:, -4:], prefix), q)
        old[s] = net.stream(x)
        np.testing.assert_allclose(net.query(old[s], q), live[s], atol=2.e-6)
    result['random'] = net.query(old[donor], tag[:, -1])
    return result


def recovery_points(data):
    different = (data.response[:, :, 0] != data.response[:, :, 1]).any(2)
    events = different & (HISTORY >= data.change[:, None])
    count = events.cumsum(1)
    points = {0: data.change}
    for k in range(1, 9):
        points[k] = np.where(count[:, -1] >= k, (count == k).argmax(1)+1, -1)
    assert np.array_equal(data.late, points[6])
    return points


def measure_choices(info, data, path, values, methods, rows):
    truth = data.outcomes[I, path[:, -1]]
    partner = data.outcomes[I, 1-path[:, -1]]
    forecasts = {key: mix(values, g) for key, g in methods.items()}
    macro = []
    for task, name in [(1, 'majority'), (2, 'parity')]:
        for event, label in enumerate(('answer', 'check')):
            valid, opposite = subset(truth, partner, data.task, task, event)
            scores = {k: accuracy(v, truth, event) for k, v in forecasts.items()}
            for panel, mask in [('opposite', opposite), ('discordant', valid)]:
                means = {k: a[mask].mean() for k, a in scores.items()}
                rows.append(dict(**info, endpoint=name+'_'+label, panel=panel, n=mask.sum(),
                                 **means, over_blend=means['online']-means['blend'],
                                 over_reset4=means['online']-means['reset4']))
                if panel == 'opposite':
                    macro.append(means)
    return {'macro_'+k: np.mean([m[k] for m in macro]) for k in methods}


def run(tmp, out, pair):
    data = draw(tmp, pair)
    points = recovery_points(data)
    tag = data.cue.prod(2)
    values, oracle, pasts = {}, {}, {}
    for key, path in data.route.items():
        pasts[key] = data.past(path)
        values[key] = channel_values(base(), data.evidence(path))
        oracle[key] = filter_known_laws(tag, pasts[key], data.response)
    for key in ('BS', 'SB'):
        # At least the final 16 observations used by the frozen base are identical.
        assert np.array_equal(values[key], values[key[1]*2])
    channels, choices, recovery, paired = [], [], [], []
    for rep, (previous, decoder) in enumerate(load()):
        net = Tracker.load(out / f'tracker{rep}.npz')
        forecasts = decode(data.signals, decoder)
        donor = np.random.default_rng(4370000 + 10*pair + rep).permutation(N)
        all_traces = {}
        for key, path in data.route.items():
            info = dict(pair=pair+1, seed=rep, condition=key)
            past = pasts[key]
            traces, _ = last_match(tag, past, forecasts)
            traces['filter'] = oracle[key]
            traces['online'] = predict(net, tag, past, forecasts)
            all_traces[key] = traces
            for count, times in points.items():
                ids = I[times >= 0]
                assert len(ids)
                ix = (ids, times[ids])
                results = {k: credit(v[ix], path[ix]).mean() for k, v in traces.items()}
                recovery.append(dict(**info, events=count, n=len(ids), **results))

            methods = {k: v[:, -1] for k, v in traces.items()}
            methods['hard'] = np.sign(methods['online'])
            methods.update(interventions(net, tag, past, data.past(1-path), forecasts,
                                         donor, methods['online']))
            raw, q = inputs(data.evidence(path), data.signals[:, -16:])
            methods['frozen329'] = previous.query(previous.stream(expand(raw)), q)
            scores = {k: credit(v, path[:, -1]).mean() for k, v in methods.items()}
            macro = measure_choices(info, data, path, values[key], methods, choices)
            row = dict(**info, **scores, **macro)
            for other in ('follow', 'stay', 'blend', 'reset4', 'twin', 'random', 'frozen329'):
                row['over_'+other] = scores['online'] - scores[other]
                row['macro_over_'+other] = macro['macro_online'] - macro['macro_'+other]
            row['random_over_twin'] = scores['random'] - scores['twin']
            channels.append(row)

        # Compare a switched history to a stable one with the same post-switch path.
        for key in ('BS', 'SB'):
            end, start = key[1]*2, key[0]*2
            a, b = all_traces[key], all_traces[end]
            path = data.route[key]
            aligned = HISTORY >= data.change[:, None]-1
            assert np.array_equal(pasts[key][aligned], pasts[end][aligned])
            same_prefix = STEPS <= data.change[:, None]
            for k in a:
                assert np.array_equal(a[k][same_prefix], all_traces[start][k][same_prefix])
            eligible = I[data.late >= 0]
            ix = (eligible, data.change[eligible])
            jx = (eligible, data.late[eligible])
            fx = (eligible, data.change[eligible]+3)
            assert len(eligible)
            for k in a:
                first = credit(a[k][ix], path[ix])
                late = credit(a[k][jx], path[jx])
                ref_first = credit(b[k][ix], path[ix])
                ref_late = credit(b[k][jx], path[jx])
                four = credit(b[k][fx], path[fx]) - credit(a[k][fx], path[fx])
                paired.append(dict(pair=pair+1, seed=rep, condition=key, method=k,
                    n=len(eligible), first=first.mean(), after6=late.mean(),
                    gain=(late-first).mean(), stable_first=ref_first.mean(), stable_after6=ref_late.mean(),
                    initial_gap=(ref_first-first).mean(), residual_gap=(ref_late-late).mean(),
                    gap_closed=(ref_first-first-ref_late+late).mean(),
                    stable_advantage_after_four_common=four.mean(),
                    changed_after_four_common=(np.sign(a[k][fx]) != np.sign(b[k][fx])).mean(),
                    absolute_change_after_four_common=np.abs(a[k][fx]-b[k][fx]).mean()))
    for name, rows in [('channels', channels), ('choices', choices),
                       ('recovery', recovery), ('paired', paired)]:
        pd.DataFrame(rows).to_csv(out / f'{name}_{pair}.csv', index=False)


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
