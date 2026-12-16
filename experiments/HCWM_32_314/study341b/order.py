"""Matched timing diagnostic. The identity of the future route can be delayed."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from study341.experiment import (SEEDS,FEE,PRICE,ROUTES,train,features,decide,physical,
    oracle,evaluate,test,decide_tests,manifest)


def late(pred,prob):
    paid = prob@(pred-FEE).max(-1)-PRICE[:,None]
    return np.full(4,paid.mean(1).argmax()),(pred-FEE).argmax(-1)


def record(rows,seed,tag,law,port,act,diag):
    for row in evaluate(*law,port,act):
        rows.append((seed,tag,*row,int(port[ROUTES.index(row[1])]==diag)))


def table(rows):
    return pd.DataFrame(rows,columns=['seed','method','fault','route','shared','net',
        'correct','buy','protect_memory','protect_relay','diagnostic'])


def opportunity(out):
    rows = []
    for alias in (False,True):
        for bits in (1,2):
            law = physical(1,alias,bits)
            early,act,v = oracle(*law)
            port = np.full(4,v.mean(1).argmax())
            for tag,q in [('early',early),('late',port),('skip',np.zeros(4,int))]:
                record(rows,bits,f'{tag}_{int(alias)}',law,q,act,1)
            gap = v.mean(1).max()-v[0].mean()
            if alias:
                assert abs(gap)<1.e-12
            else:
                assert gap>.01
                if bits==2:
                    threshold = gap/2
    frame = table(rows).rename(columns={'seed':'bits'})
    frame.to_csv(out/'ideal.csv',index=False)
    for bits in (1,2):
        cells = frame[(frame.bits==bits)&(frame.method=='late_0')]
        assert len(cells)==8 and cells.correct.min()>.75
    (out/'threshold.txt').write_text(f'{threshold:.17g}\n')
    return threshold


def run(out):
    out.mkdir(exist_ok=False)
    threshold = opportunity(out)
    rows,counts,params = [],[],[]
    for seed in range(SEEDS):
        diag = 1+seed%2
        data = train(seed,diag,stream=3415000)
        counts.append(data)
        prob,base,axis,z,direct = features(data)
        pred = np.clip(base+z[:,None,None]*axis,0,1)
        port,act = late(pred,prob)
        before = decide(pred,prob)
        assert np.array_equal(before[1],act)
        law = physical(diag)
        _,ideal,_ = oracle(*law)
        skip = np.zeros(4,int)
        params.append((prob,base,axis,z,before[0],port,act))
        methods = {'late':(port,act),'early':before,'direct':late(direct,prob),
                   'ideal_skip':(skip,ideal),'alias':(port,act),
                   'observer':(port,(pred-FEE).argmax(-1))}
        for name,(q,a) in methods.items():
            record(rows,seed,name,physical(diag,True) if name=='alias' else law,q,a,diag)
    np.savez_compressed(out/'training.npz',counts=np.stack(counts))
    np.savez_compressed(out/'parameters.npz',**{k:np.stack(v) for k,v in zip(
        ('prob','base','axis','state','early','late','action'),zip(*params))})
    df = table(rows)
    for first in range(0,SEEDS,20):
        df[df.seed.between(first,first+19)].to_csv(out/f'pairs{first:02}.csv.gz',
            index=False,compression={'method':'gzip','mtime':0})
    df.groupby(['method','fault','route','shared']).mean().drop(columns='seed').to_csv(out/'cells.csv')
    x = df.groupby(['seed','method'])[['net','correct','buy','diagnostic']].mean()
    x.to_csv(out/'seeds.csv')
    x.groupby('method').mean().to_csv(out/'means.csv')
    net = x.net.unstack()
    np.testing.assert_array_equal(net.late,net.observer)
    z = df.groupby(['seed','method','fault','shared']).correct.mean().unstack([1,2,3])
    primary = test('late_over_ideal_skip',net.late-net.ideal_skip,threshold)
    tests = [test(f'correct_{f}_{s}',z['late',f,s],.75) for f in (0,1) for s in (0,1)]
    tests += [test(f'private_change_{f}',z['late',f,0]-z['early',f,0],0) for f in (0,1)]
    tests += [test('late_over_alias',net.late-net.alias,0),
              test('late_over_direct',net.late-net.direct,0),
              test('early_over_late_net',net.early-net.late,0)]
    decide_tests(primary,tests,out)
    manifest(out)


if __name__=='__main__':
    run(Path(sys.argv[1]))
