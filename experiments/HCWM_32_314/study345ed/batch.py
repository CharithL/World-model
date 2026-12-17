from pathlib import Path
from fractions import Fraction
from collections import defaultdict
import argparse
import hashlib
import sys
import numpy as np
from repair import evaluate, PARTS
from score import save


def total(rows, key):
    return sum(r[key] for r in rows)


def group(rows, fields):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[s] for s in fields)].append(r)
    return groups


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=False)
    print('python', sys.version.split()[0], 'numpy', np.__version__, 'partitions', len(PARTS))
    rows, costs, caps = [], [], []
    for seed in range(100,132):
        r, c, a = evaluate(seed)
        rows.extend(r)
        costs.extend(c)
        caps.extend(a)
    assert len(rows)==512 and len(costs)==1536 and len(caps)==6144
    save(out/'policies.csv', rows)
    save(out/'prices.csv', costs)
    for j in range(4):
        save(out/f'channels{j}.csv', [r for r in caps if (r['seed']-100)//8 == j])
    summary, frontier, loss, regret = [], [], {}, {}
    for (panel, name), rs in group(rows, ('panel','policy')).items():
        n = total(rs, 'n')
        net = Fraction(total(rs,'net_quarters'), 4*n)
        gap = Fraction(total(rs,'loss_quarters'), 4*n)
        regret[panel, name] = gap
        summary.append(dict(panel=panel, policy=name, n=n, net_exact=str(net), net=float(net),
                            loss_exact=str(gap), loss=float(gap), agreement=total(rs,'correct')/n,
                            write_rate=total(rs,'writes')/n, harmful=total(rs,'harmful')/n,
                            missed=total(rs,'missed')/n))
    save(out/'summary.csv', summary)
    for (panel, flag, k), rs in group(caps, ('panel','free_eq','states')).items():
        n = total(rs,'n')
        gap = Fraction(total(rs,'loss_quarters'), 4*n)
        loss[panel, flag, k] = gap
        frontier.append(dict(panel=panel, free_eq=flag, states=k, loss_exact=str(gap), loss=float(gap)))
    save(out/'frontier.csv', frontier)
    tests = []
    def check(label, ok):
        decision = 'PASS' if ok else 'FAIL'
        tests.append(dict(id=len(tests)+1, criterion=label, decision=decision))
        print(len(tests), decision, label)
    check('All equality-only loss >= .04', loss['all',1,1] >= Fraction(1,25))
    check('Never-true equality-only loss >= .04', loss['never',1,1] >= Fraction(1,25))
    check('All requires four states alone', loss['all',0,3] > 0 and loss['all',0,4] == 0)
    check('All requires three additional states given equality', loss['all',1,2] > 0 and loss['all',1,3] == 0)
    check('Never-true requires two states alone', loss['never',0,1] > 0 and loss['never',0,2] == 0)
    check('Priced mismatch loss >= .04', regret['all','priced_mismatch'] >= Fraction(1,25))
    check('Routed loss <= .02 on both panels', max(regret[p,'routed'] for p in ('all','never')) <= Fraction(1,50))
    check('Routed gain over joint >= .03 on all', regret['all','joint']-regret['all','routed'] >= Fraction(3,100))
    check('Early flags incur strictly positive loss', regret['all','early_flags'] > 0)
    check('Fitted table incurs strictly positive loss', regret['all','table'] > 0)
    save(out/'checks.csv', tests)
    files = sorted(out.glob('*.csv'))
    assert len(files) == 9
    with (out/'manifest.sha256').open('w') as f:
        for p in files:
            print(hashlib.sha256(p.read_bytes()).hexdigest(), ' '+p.name, file=f)
    print('files', len(files), 'manifest', hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
