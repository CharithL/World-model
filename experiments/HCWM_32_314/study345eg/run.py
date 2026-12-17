from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import hashlib
import sys
import numpy as np
import scipy
from network import gradient_check
from study import run_seed
from score import SEEDS,save,summarize


def main():
    p=argparse.ArgumentParser();p.add_argument('out',type=Path)
    p.add_argument('--workers',type=int,default=6);args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=False);(args.out/'weights').mkdir()
    print('python',sys.version.split()[0],'numpy',np.__version__,'scipy',scipy.__version__)
    gradient_check();print('gradient check passed',flush=True)
    rows=[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for seed,result in zip(SEEDS,pool.map(run_seed,[(s,args.out) for s in SEEDS])):
            assert all(r['seed']==seed for r in result)
            rows.extend(result);print('completed',seed,flush=True)
    save(args.out/'scores.csv',rows);summarize(args.out)
    files=sorted(args.out.rglob('*.csv'));assert len(files)==35
    with (args.out/'manifest.sha256').open('w') as f:
        for path in files:
            print(hashlib.sha256(path.read_bytes()).hexdigest(),
                  ' '+str(path.relative_to(args.out)),file=f)
    print('files',len(files),'manifest',
          hashlib.sha256((args.out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main()
