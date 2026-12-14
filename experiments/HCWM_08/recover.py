import numpy as np, csv
from previous import learn
def whiten(y):
    d,v=np.linalg.eigh(y.T@y/len(y))
    use=d>.05
    return v[:,use]/np.sqrt(d[use])
def binary(x,z):
    # Jointly search a binary direction and a correction for predictable components.
    b=np.linalg.lstsq(z,x,rcond=None)[0]
    H=whiten(x-z@b)
    if not H.size:return None
    # minimize binary quantization error while preventing duplicates
    g=np.column_stack([z,(x-z@b)@H])
    r=np.random.default_rng(417);q=r.normal(size=(H.shape[1],18))
    y=np.sign(g[:,z.shape[1]:]@q)
    inv=np.linalg.pinv(g)
    for _ in range(14):
        p=inv@y
        y=np.sign(g@p)
    err=np.mean((g@p-y)**2,axis=0)
    if z.shape[1]:err[np.max(abs(z.T@y)/len(z),axis=0)>.92]=np.inf
    j=err.argmin()
    if err[j]>.085:return None
    return b,H,p[:,j]
def apply(x,z,m):
    b,h,v=m
    return np.sign(np.column_stack([z,(x-z@b)@h])@v)
