"""Calibrate a local response map from earlier, unperturbed public scores only."""
from pathlib import Path
import sys
import numpy as np
from core import fit
N=32768
def calibrate(folder,seed):
    raw=np.fromfile(folder/f'{seed}.raw',dtype='f',count=N*72).reshape(N,72)
    assert set(np.unique(raw[:,67]))=={0,3,4}
    assert np.all(raw[:,68:70]==0)
    h=raw[:,:32].copy()
    scale=raw[:,64:67].std(0).clip(.01)
    scores=np.clip(raw[:,64:67]/scale,-5,5)
    net=fit(np.random.default_rng(3180000+seed),h,scores,[64,32],epochs=22)
    np.savez(folder/f'{seed}.npz',scale=scale,**{f'p{i}':v for i,v in enumerate(net.p)})
if __name__=='__main__':calibrate(Path(sys.argv[1]),int(sys.argv[2]))
