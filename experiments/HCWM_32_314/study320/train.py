from pathlib import Path
import sys
import numpy as np
from study320.selector import Policy

def fit(folder,rep):
    with np.load(folder/'train.npz') as data:
        hist,move,margins,y=[data[k] for k in ('hist','move','margins','utility')]
    assert len(y)==16384
    for direct in [False,True]:
        label='direct' if direct else 'selector'
        policy=Policy(3220000+rep,direct)
        rng=np.random.default_rng(3230000+rep)
        losses=[]
        for epoch in range(18):
            batch=[]
            for ix in rng.permutation(len(y)).reshape(-1,256):
                batch.append(policy.update(hist[ix],move[ix],margins[ix],y[ix],.004*(1-.85*epoch/18)))
            losses.append(np.mean(batch))
        assert np.isfinite(losses).all()
        policy.save(folder/f'{label}{rep}.npz')
        np.savetxt(folder/f'{label}{rep}.txt',losses,fmt='%.10g')

if __name__=='__main__':fit(Path(sys.argv[1]),int(sys.argv[2]))
