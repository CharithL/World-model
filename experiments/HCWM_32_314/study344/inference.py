"""Three signed votes and an outcome-only monitor calibration stream."""
from itertools import product
from pathlib import Path

import numpy as np

from study344.bound import LO, HI, N, MODES, transcripts, terminal

FIRST = 3440000
TRAIN = 1048576
BATCH = 16384
GRID = np.array(list(product((-1,1),repeat=3)),dtype=np.int8)


def teach(signs):
    # Each column of X is orthogonal to the others with squared length eight.
    x = GRID*signs
    target = np.sign(GRID.sum(1))
    w = (x.T@target)/len(x)
    assert np.all(np.sign(x@w)==target)
    return w


def accumulator(w,anchors,received,err):
    # The last learned term may be subtracted instead of added.
    term = w[2]*received
    score = anchors + np.where(err,-term,term)
    return score>0


def service(w,anchors,received,err):
    # Alternate implementation of the contracted out decision.
    return np.where(err,anchors>w[2]*received,anchors> -w[2]*received)


def verify_physics():
    checks = []
    for signs in GRID:
        w = teach(signs)
        x = GRID*signs
        anchor = x[:,:2]@w[:2]
        ref = GRID.sum(1)>0
        conflict = anchor==0
        assert conflict.sum()==4
        for f in (0,1):
            m,e = (float(HI),float(LO)) if f==0 else (float(LO),float(HI))
            for repair in (-1,0,1):
                scores = 0.
                for a,b in product((0,1),repeat=2):
                    u = float(LO) if repair==1 else e
                    v = float(LO) if repair==0 else m
                    weight = (u if a else 1-u)*(v if b else 1-v)
                    arrived = x[:,2]*(-1 if a else 1)
                    y = accumulator(w,anchor,arrived,b)
                    swapped = accumulator(w,anchor,x[:,2]*(-1 if b else 1),a)
                    assert np.array_equal(y,swapped)
                    assert np.array_equal(y,service(w,anchor,arrived,b))
                    scores += weight*(y==ref).mean()
                assert abs(scores-float(terminal(f,repair)))<1e-12
            for mode in MODES:
                probs = np.zeros(4)
                fn = service if mode=='outsourced' else accumulator
                for a,b,c,d in product((0,1),repeat=4):
                    weight = (e if a else 1-e)*(m if b else 1-m)
                    weight *= (e if c else 1-e)*(m if d else 1-m)
                    first = x[:,2]*(-1 if a else 1)
                    second = first if mode in ('cached','outsourced') else x[:,2]*(-1 if c else 1)
                    p = fn(w,anchor,first,b)
                    q = fn(w,anchor,second,b if mode=='reversed' else d)
                    probs += weight*np.bincount((2*p+q)[conflict],minlength=4)/4
                np.testing.assert_allclose(probs,list(map(float,transcripts(f,mode))),atol=1e-12,rtol=0)
                checks.append([*signs,f,mode,*probs])
    return checks


def votes(rng,shape):
    return 2*rng.integers(2,size=shape,dtype=np.int8)-1


def calibrate(job):
    seed,folder = job
    rng = np.random.default_rng(FIRST+seed)
    signs = votes(rng,3)
    w = teach(signs)
    table = np.zeros((N+1,3,2),dtype=np.int64)
    audit = np.zeros((2,N+1),dtype=np.int64)
    n = BATCH
    assert TRAIN%n==0
    for _ in range(TRAIN//n):
        f = rng.integers(2,size=n,dtype=np.int8)
        internal = np.where(f==0,float(HI),float(LO))
        external = np.where(f==1,float(HI),float(LO))
        shape = (n,N)
        left = votes(rng,shape)
        anchors = (w[0]*signs[0])*left+(w[1]*signs[1])*(-left)
        received = signs[2]*votes(rng,shape)*np.where(rng.random(shape)<external[:,None],-1,1)
        noise1 = rng.random(shape)<internal[:,None]
        noise2 = rng.random(shape)<internal[:,None]
        first = accumulator(w,anchors,received,noise1)
        last = accumulator(w,anchors,received,noise2)
        assert np.array_equal(service(w,anchors,received,noise1),first)
        assert np.array_equal(service(w,anchors,received,noise2),last)
        k = (first!=last).sum(axis=1)
        # The evaluator retains this histogram separately. Only table enters fit.
        audit += np.bincount((N+1)*f+k,minlength=2*(N+1)).reshape(audit.shape)
        action = rng.integers(3,size=n)
        clean = votes(rng,(n,3))
        features = clean*signs
        source = rng.random(n)<np.where(action==2,float(LO),external)
        fault = rng.random(n)<np.where(action==1,float(LO),internal)
        base = features[:,:2]@w[:2]
        cue = features[:,2]*np.where(source,-1,1)
        prediction = accumulator(w,base,cue,fault)
        assert np.array_equal(prediction,service(w,base,cue,fault))
        outcome = (prediction==(clean.sum(axis=1)>0))
        ix = 2*(3*k+action)+outcome
        table += np.bincount(ix,minlength=table.size).reshape(table.shape)
    assert table.sum()==audit.sum()==TRAIN
    path = Path(folder)/f'{seed:02d}.npz'
    np.savez_compressed(path,counts=table,weights=w,orientations=signs,diagnostic_audit=audit)
    print(f'Fit data {seed:02d} complete',flush=True)
