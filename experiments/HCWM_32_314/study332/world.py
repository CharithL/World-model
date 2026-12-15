"""Paired exogenous paths. All observation and calibration splits are by body."""
from pathlib import Path
import sys
import numpy as np

from study325.data import N, I
from study326.study import action, channel_values
from study328.study import base

J = np.arange(49)
MODES = ('BS', 'SB')


def bodies(pair):
    if pair < 8:  # Reuse 3.31 evaluation pairings, with fresh environment streams.
        return 31109 + 2*pair, 31110 + 2*((pair+1) % 8)
    return 31201+2*(pair-8), 31202+2*(pair-8)


class World:
    def __init__(self, tmp, pair):
        self.pair = pair
        rng = np.random.default_rng(4430000+pair)
        self.order = rng.integers(2, size=(N, 1)) ^ np.arange(2)
        def read(k, kind, shape):
            file = tmp / f'{2*pair+k}.{kind}'
            assert file.stat().st_size == 4*N*np.prod(shape)
            return np.memmap(file, dtype='f', mode='r', shape=(N, *shape))
        hist = np.stack([read(k, 'history', (48, 37)) for k in range(2)], axis=1)
        hist = hist[I[:, None], self.order].transpose(0, 2, 1, 3)
        self.h = hist[..., :32]
        self.scores = hist[..., 32:35].copy()
        self.response = 2*hist[..., 35:]-1
        self.probes = [read(k, 'query', (33, 75)) for k in range(2)]
        assert np.isfinite(hist).all()
        assert np.array_equal(self.response, action(self.scores))
        self.high, self.low = (rng.random((N,49)) < p for p in (.32, .025))
        self.high[:,0] = self.low[:,0] = False
        self.anchor = rng.integers(2, size=(N,1))
        polarity0 = rng.integers(2, size=(N,1))
        parity = ((self.high ^ self.low).cumsum(1) % 2) ^ polarity0
        cmd = rng.integers(2, size=(N,49))*2-1
        self.cue = np.stack([cmd, cmd*(1-2*parity)], axis=2).astype('f')
        self.tag = self.cue.prod(2)
        self.stake = rng.integers(-127,128,size=(N,2),dtype=np.int16).astype('b')
        self.noise = rng.random((N,48)) < .20
        self.changes = {'standard': rng.integers(16,29,size=N),
                        'early': rng.integers(10,16,size=N)}
        self.informative = (self.response[:,:,0]!=self.response[:,:,1]).any(-1)

    def log(self, out):
        packed = np.stack([self.high, self.low, self.cue[:,:,0]>0, self.tag>0], axis=1)
        np.savez_compressed(out/f'draw{self.pair:02}.npz', exogenous=np.packbits(packed,axis=2),
                            first=self.order[:,0].astype('b'), anchor=self.anchor.astype('b'),
                            decoder_noise=np.packbits(self.noise,axis=1), stake=self.stake,
                            standard=self.changes['standard'].astype('b'),
                            early=self.changes['early'].astype('b'))

    def path(self, mode, schedule):
        k = self.changes[schedule]
        fast = (J < k[:,None]) if mode == 'BS' else (J >= k[:,None])
        walk = np.where(fast,self.high,self.low).cumsum(1) % 2
        route = walk ^ walk[I,k-1,None] ^ self.anchor
        polarity = route ^ (self.tag<0)
        assert np.array_equal(np.diff(polarity,axis=1)!=0, np.where(fast,self.low,self.high)[:,1:])
        assert np.array_equal(route[I,k-1],self.anchor[:,0])
        past = self.response[I[:,None],J[:-1],route[:,:-1]]
        return route, past

    def when(self, schedule):
        count = (self.informative & (J[:-1] >= self.changes[schedule][:,None])).cumsum(1)
        valid = count[:,-1] >= 6
        # Use an in-range placeholder for incomplete rows and exclude them from every score.
        t = np.where(valid, (count==6).argmax(1)+1, 48)
        assert t.min()>=16 and (count[I[valid], t[valid]-1]==6).all()
        return t, valid

    def query(self, t, path, past, mask=False):
        q = np.stack([p[I,t-16] for p in self.probes],axis=1)[I[:,None],self.order]
        assert (q[:,0,3:5]==q[:,1,3:5]).all() and np.isfinite(q).all()
        task = q[:,0,3].astype(int)
        assert np.array_equal(task,1+I%2)
        raw = q[:,:,5:].reshape(N,2,2,35)
        assert np.array_equal(raw[:,0,:,34],raw[:,1,:,34])
        assert (raw[:,0,0,34]!=raw[:,0,1,34]).all()
        masks = ((raw[:,0,:,34,None].astype(int)>>np.arange(8))&1).astype('f')
        outcomes = 2*raw[...,32:34]-1
        current = path[I,t]
        err = (q[I,current,0]>0)!=q[:,0,4]
        def unit(x):
            return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-8)
        last = t[:,None]-16+np.arange(16)
        hist = self.h[I[:,None],last].transpose(0,2,1,3)
        cos = (unit(hist) @ unit(raw[...,:32]).swapaxes(-1,-2)).transpose(0,3,2,1)
        strength = q[:,:,:3].reshape(N,6).copy()
        if mask:
            strength[:] = 0
        obs = (past[I[:,None],last], self.cue[I[:,None],t[:,None]-16+np.arange(17)],
               strength, masks, cos)
        values = channel_values(base(),obs)
        assert np.isfinite(values).all()
        return current, task, outcomes, values, err


if __name__ == '__main__':
    if sys.argv[1] == 'slots':
        for p in range(16):
            for i, b in enumerate(bodies(p)):
                print(p, 2*p+i, b)
    elif sys.argv[1] == 'draws':
        tmp, out, pair = Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4])
        World(tmp,pair).log(out)
