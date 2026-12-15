"""Fit only on the original score-scaling sample, never on held-out episodes."""
import sys
from pathlib import Path
import numpy as np
from core import fit

def calibrate(folder,seed):
    raw=np.fromfile(folder/'original'/f'{seed}.raw',dtype='f',count=8192*72).reshape(8192,72)
    assert np.all(raw[:,67]==0)
    x=raw[:,:32].copy()
    public=raw[:,64:67].copy()
    scale=public.std(0).clip(.01)
    y=np.clip(public/scale,-5,5)
    net=fit(np.random.default_rng(3190000+seed),x,y,[64,32],epochs=22)
    np.savez(folder/f'{seed}.npz',scale=scale,**{f'p{i}':v for i,v in enumerate(net.p)})
if __name__=='__main__':calibrate(Path(sys.argv[1]),int(sys.argv[2]))
