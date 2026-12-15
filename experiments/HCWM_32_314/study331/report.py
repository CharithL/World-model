"""Inference uses eight disjoint test pairs. Episodes and fits are not replicates."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t


def summarize(out):
    def collect(name, expected):
        shards = [out / f'{name}_{i}.csv' for i in range(4, 12)]
        table = pd.concat([pd.read_csv(f, float_precision='round_trip') for f in shards],
                          ignore_index=True)
        assert len(table) == expected and not table.isna().any().any()
        assert np.isfinite(table.select_dtypes('number').values).all()
        table.to_csv(out / f'{name}.csv', index=False)
        for f in shards:
            f.unlink()
        return table

    channels = collect('channels', 128)
    choices = collect('choices', 128*8)
    recovery = collect('recovery', 128*9)
    paired = collect('paired', 64*6)
    summaries, tests = [], []
    def record(label, d, rules=None, group=None):
        per_pair = d.drop(columns=['seed', 'n', 'events'], errors='ignore').groupby('pair').mean(numeric_only=True)
        assert list(per_pair.index) == list(range(5, 13))
        for metric in per_pair:
            value = per_pair[metric].mean()
            width = t.ppf(.975, 7)*per_pair[metric].sem()
            row = dict(endpoint=label, metric=metric, mean=value, lo=value-width, hi=value+width)
            summaries.append(row)
            if rules and metric in rules:
                tests.append(dict(**row, family=group, threshold=rules[metric],
                                  passed=int(row['lo'] > rules[metric])))

    for key, d in channels.groupby('condition'):
        record('identification_'+key, d)
    changed = channels.condition.isin(['BS', 'SB'])
    record('switched', channels[changed], dict(online=.70, over_follow=0., over_stay=0.,
           over_reset4=0., over_twin=.10, random_over_twin=.05), 'tracking')
    record('switched_strong', channels[changed][['pair', 'seed', 'over_blend', 'macro_over_blend']],
           dict(over_blend=0., macro_over_blend=0.), 'beyond_mixture')
    for (key, count), d in recovery.groupby(['condition', 'events']):
        record(f'recovery_{key}_{count}', d)
    for (key, method), d in paired.groupby(['condition', 'method']):
        record('paired_'+key+'_'+method, d)
    for method, d in paired.groupby('method'):
        record('paired_both_'+method, d, dict(initial_gap=0., gain=0., gap_closed=0.,
               stable_advantage_after_four_common=0.) if method == 'online' else None,
               'adaptation')
    for (endpoint, panel), d in choices[choices.condition.isin(['BS', 'SB'])].groupby(['endpoint', 'panel']):
        record(endpoint+'_'+panel, d, dict(online=.55, over_reset4=0.) if panel == 'opposite'
               else None, 'transfer')
    assert len(tests) == 20
    pd.DataFrame(summaries).to_csv(out / 'summary.csv', index=False)
    pd.DataFrame(tests).to_csv(out / 'criteria.csv', index=False)
    print(pd.DataFrame(tests).to_string(index=False))


if __name__ == '__main__':
    summarize(Path(sys.argv[1]))
