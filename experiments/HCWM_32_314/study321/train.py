from pathlib import Path
import sys
import numpy as np
from study321.policy import Temporal

def augment(hist,move,rng):
    # Inputs are independent batch copies. Zero represents unavailable feedback.
    n=len(hist)
    mode=rng.integers(6,size=n)
    hist[mode==1,:,:,5]*=np.where(rng.random(((mode==1).sum(),1,16))<.2,-1,1)
    move[mode==1,:,1]*=np.where(rng.random(((mode==1).sum(),1))<.2,-1,1)
    move[mode>=2,:,1]=0
    hist[mode==3,:,-8:,5]=0
    hist[mode==4,:,:,5]=0
    hist[mode==5,:,-8:,5]=0
    hist[mode==5,:,-8:,2:4]=0

def fit(folder,rep):
    with np.load(folder/'train.npz') as z:
        h,m,v,y=[z[k] for k in ('hist','move','margins','utility')]
    assert len(h)==16384
    for tag in ('temporal','direct'):
        model=Temporal(3320000+rep,tag=='direct')
        rng=np.random.default_rng(3330000+rep)
        losses=[]
        for ep in range(18):
            loss=[]
            for ix in rng.permutation(len(h)).reshape(-1,256):
                a,b=h[ix],m[ix]
                augment(a,b,rng)
                loss.append(model.update(a,b,v[ix],y[ix],.004*(1-.85*ep/18)))
            losses.append(np.mean(loss))
        assert np.isfinite(losses).all()
        model.save(folder/f'{tag}{rep}.npz')
        np.savetxt(folder/f'{tag}{rep}.txt',losses,fmt='%.10g')
if __name__=='__main__':fit(Path(sys.argv[1]),int(sys.argv[2]))
