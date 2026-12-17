from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import hashlib
import sys
import numpy as np
from network import gradient_check
from study import train_batch,run_seed,planner
from score import SEEDS,save,summarize


def main():
    p=argparse.ArgumentParser();p.add_argument('out',type=Path)
    p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    print('python',sys.version.split()[0],'numpy',np.__version__)
    gradient_check(train_batch);print('gradient check passed',flush=True)
    grid,val=planner(.125,.25)
    assert abs(val[0,len(grid)//2]/64-.473086528119438)<1e-10
    print('E-I value matches',val[0,len(grid)//2]/64)
    names=['scores','detail','active','weights','loss']
    rows={name:[] for name in names}
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for seed,result in zip(SEEDS,pool.map(run_seed,SEEDS)):
            for name,part in zip(names,result):
                if name=='weights':
                    save(a.out/f'weights{seed}.csv',part)
                else:
                    rows[name].extend(part)
                    save(a.out/(name+'.csv'),rows[name])
            print('completed',seed,flush=True)
    summarize(a.out)
    files=sorted(a.out.rglob('*.csv'))
    with (a.out/'manifest.sha256').open('w') as f:
        for path in files:
            print(hashlib.sha256(path.read_bytes()).hexdigest(),' '+str(path.relative_to(a.out)),file=f)
    print('files',len(files),'manifest',hashlib.sha256((a.out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main()
