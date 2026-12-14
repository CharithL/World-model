from recover import *
from scipy.signal import lfilter
from scipy.optimize import linear_sum_assignment
def ar(r,n,rate):
    z=r.normal(size=(n+128,len(rate)))
    return np.array([lfilter([np.sqrt(1-a*a)],[1,-a],v)[128:] for a,v in zip(rate,z.T)]).T
def fit(x,u,method):
    if method=='no_motor': b=np.zeros((u.shape[1],x.shape[1]))
    else:b=np.linalg.lstsq(u,x,rcond=None)[0]
    y=x-u@b
    H=whiten(y);q=y@H
    if method=='shuffle':q=np.random.default_rng(7).permutation(q)
    t=q[1:].T@q[:-1]/(len(q)-1)
    d,v=np.linalg.eigh((t+t.T)/2)
    use=abs(d)>.18
    return b,H@v[:,use],d[use]
def run(seed):
    r=np.random.default_rng(3000+seed)
    n=8192;m=3072;k=1+seed%4
    mat=r.normal(size=(4+k+4,36));mat/=np.linalg.norm(mat,axis=1,keepdims=True)
    u=ar(r,n+m,[.7,.5,.85,.3])
    base=u@mat[:4]+r.normal(size=(n+m,4))@mat[-4:]+r.normal(0,.1,(n+m,36))
    for mode in ['distinct','same','white','weak']:
        rate={'distinct':[.92,.62,-.75,.33],'same':[.8]*4,'white':[0]*4,'weak':[.12]*4}[mode][:k]
        z=ar(r,n+m,rate)
        x=base+z@mat[4:4+k]
        for method in (['full','no_motor','shuffle'] if mode=='distinct' else ['full']):
            b,v,d=fit(x[:n],u[:n],method)
            y=x-u@b
            latent=y@v
            corr=np.corrcoef(np.column_stack([latent[n:],z[n:]]).T) if len(d) else None
            strong=0
            if len(d):
                h=abs(corr[:len(d),len(d):])
                i,j=linear_sum_assignment(-h)
                strong=np.sum(h[i,j]>.9)
            dec=np.linalg.lstsq(latent[:n],y[:n],rcond=None)[0]
            scores=[]
            for gap in [1,4,8]:
                # Known future actions; only initial sensory observation is available.
                pred=(latent[n:-gap]*(d**gap))@dec
                truth=y[n+gap:]
                scores.append(1-np.sum((truth-pred)**2)/np.sum(truth**2))
            yield [seed,mode,method,k,len(d),int(k==len(d)),strong/k,*scores]
if __name__=='__main__':
    with open('temporal.csv','w') as f:
        o=csv.writer(f);o.writerow('seed condition method true_count found exact fraction gain1 gain4 gain8'.split())
        for s in range(100):o.writerows(run(s))
