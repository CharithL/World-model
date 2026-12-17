"""Deterministic parallel driver."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import hashlib
import sys
import numpy as np
import scipy
from qnet import gradient_check
from study import run_seed
from score import SEEDS,save,summarize


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--workers',type=int,default=6)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/'weights').mkdir()
    print('python',sys.version.split()[0],'numpy',np.__version__,'scipy',scipy.__version__)
    gradient_check()
    print('gradient check passed',flush=True)
    selections,candidates,scores=[],[],[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for info,detail,rows in pool.map(run_seed,[(s,args.out) for s in SEEDS]):
            print('completed',info['seed'],flush=True)
            selections.append(info);candidates.append(detail);scores.extend(rows)
    save(args.out/'selection.csv',selections)
    save(args.out/'candidates.csv',candidates)
    save(args.out/'scores.csv',scores)
    summarize(args.out)
    files=sorted(args.out.rglob('*.csv'))
    assert len(files)==37
    with (args.out/'manifest.sha256').open('w') as f:
        for p in files:
            print(hashlib.sha256(p.read_bytes()).hexdigest(),' '+str(p.relative_to(args.out)),file=f)
    print('files',len(files),'manifest',
          hashlib.sha256((args.out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':
    main()
