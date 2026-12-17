"""Deterministic batch driver. Preserve the original directory on any failure."""
from concurrent.futures import ProcessPoolExecutor
import argparse
import hashlib
from pathlib import Path
import sys
import numpy as np
import scipy
from network import gradient_check
from train import one
from score import N, save, summarize


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    parser.add_argument('--workers', type=int, default=6)
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    (out/'weights').mkdir()
    print('python', sys.version.split()[0], 'numpy', np.__version__, 'scipy', scipy.__version__)
    gradient_check()
    print('gradient check passed', flush=True)
    rows = [[], [], [], []]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for j, (seed, audit, detail, scores) in enumerate(pool.map(one, [(i, out) for i in range(N)])):
            assert seed['seed'] == j
            rows[0].append(seed)
            rows[1].extend(audit)
            rows[2].extend(detail)
            rows[3].extend(scores)
            print('completed', j, flush=True)
    for name, data in zip(('seeds', 'selection', 'candidates', 'scores'), rows):
        save(out/(name+'.csv'), data)
    summarize(out)
    files = sorted(out.rglob('*.csv'))
    assert len(files) == N+6
    with (out/'manifest.sha256').open('w') as f:
        for p in files:
            print(hashlib.sha256(p.read_bytes()).hexdigest(), ' '+str(p.relative_to(out)), file=f)
    print('files', len(files), 'manifest', hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
