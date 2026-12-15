"""Generate common scenes, then encode them without changing their latent laws."""
from pathlib import Path
from types import SimpleNamespace
import numpy as np

WORLDS = ['known','missing','joint','null']
RATES = np.array([0,.26667,.53333,.8],np.float32)
PIN = np.float32(.4)
BASE = np.float32(.03)


def read(path,seed):
    with Path(path).open('rb') as f:
        def load(n,t):
            return np.fromfile(f,np.uint8,n*t*4).reshape(n,t,4).astype(np.int32)
        scenes = {name:load(n,t) for name,n,t in [
            ('fit',320*128,24),('screen',8192,13),('select',2048,24),
            ('test',2048,24),('rank',4096,13),('switch',4096,13)]}
        for name in ['legacy','matched']:
            x = np.fromfile(f,np.uint8,2048*2*12*2).reshape(4096,12,2)
            z = np.zeros((4096,13,4),np.int32)
            z[:,:12,0],z[:,:12,3] = x[:,:,0],x[:,:,1]
            z[:,12,0] = 3
            z[:,12,1] = np.tile([1,2],2048)
            scenes[name] = z
        live = np.fromfile(f,np.float32).reshape(1024,96*4+6)
    m = scenes['matched']
    assert np.array_equal(m[::2,:,3],m[1::2,:,3])
    assert np.array_equal(m[::2,11,0],m[1::2,11,0])
    assert np.array_equal(np.sort(m[::2,:,0]),np.sort(m[1::2,:,0]))
    assert np.array_equal(np.minimum(m[::2,:,0],2),np.minimum(m[1::2,:,0],2))
    # Query is always at delay 3. No step-13 feedback is used.
    for name in ('switch','rank'):
        scenes[name][:,12,0]=3
    sh = m.copy()
    rng = np.random.default_rng(seed+105)
    sh[:,:12,0] = np.take_along_axis(sh[:,:12,0],rng.random((4096,12)).argsort(1),axis=1)
    scenes['shuffled'] = sh
    z = live[:,:384].reshape(-1,96,4)
    scenes['live'] = z.astype(np.int32)
    return scenes, z[:,:,2],z[:,:,3],live[:,384:].reshape(-1,2,3)


def encode(scenes,seed,world,j):
    """One fixed simulator. Invert the assignment of uniform sensor values."""
    r = np.random.default_rng(seed)
    output = {}
    for name,z in scenes.items():
        d,s,a,e = z.transpose(2,0,1)
        paired = name in ('legacy','matched','shuffled')
        shape = (len(z)//(2 if paired else 1),z.shape[1])
        u = r.integers(4,size=(11,*shape),dtype=np.int32)
        if paired:
            u = u.repeat(2,axis=1)
        left,right,sham = u[:3]
        pool = u[3:]
        if world=='known':
            right = (d-left)%4
        elif world=='missing':
            pool[j] = d
        elif world=='joint':
            pool[j] = (d-left)%4
        else:
            assert world=='null'
        ab=4*left+right
        output[name]=SimpleNamespace(d=d,s=s,a=a,e=e,base=left,core=ab,
                                     x=pool,sham=sham,right=right)
    return output


def key(z,name,pick):
    if name=='base':
        return z.base
    if name=='core':
        return z.core
    if name in ('direct','supervised'):
        return z.d
    if name=='sham':
        return 4*z.core+z.sham
    if name=='swap_x':
        return 4*z.core+z.sham
    if name=='swap_b':
        return 4*(4*z.base+z.sham)+z.x[pick]
    assert name=='candidate'
    return 4*z.core+z.x[pick]


def action_error(state,d,action,u,b,scale):
    p=np.where((state==1)&(action!=1), PIN,
        np.where((state==2)&(action!=2),RATES[d],np.float32(0)))
    return ((u<p*np.float32(scale))!=(b<BASE)).astype(np.int32)


def emissions(scale):
    p = np.zeros((4,3,3),np.float32)   # delay, action, state
    p[:,[0,2],1]=PIN
    p[:,[0,1],2]=RATES[:,None]
    p *= np.float32(scale)
    return p*(1-BASE)+(1-p)*BASE


def update(bel,prob,e):
    y=bel*np.where(e[:,None],prob,1-prob)
    y/=y.sum(1,keepdims=True)
    return y*np.float32(.95)+(1-y)*np.float32(.025)
