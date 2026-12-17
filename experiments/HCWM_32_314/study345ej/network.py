"""Deterministic tanh RNN trained from sparse probe labels."""
import numpy as np

H=12


def rng(seed,role):return np.random.default_rng([34510,seed,role])


def initial(seed):
    g=rng(seed,0)
    def matrix(n,m):return g.normal(0,(2/(n+m))**.5,(n,m)).astype('f8')
    return dict(X=matrix(3,H),R=matrix(H,H),b=np.zeros(H),
                O=matrix(H,1)[:,0],d=np.zeros(1))


def sigmoid(x):
    return np.where(x>=0,1/(1+np.exp(-x)),np.exp(x)/(1+np.exp(x)))


def forward(p,x,reset=False):
    batch,time,_=x.shape
    hs=np.zeros((batch,time+1,H));pred=np.zeros((batch,time))
    for t in range(time):
        previous=np.zeros_like(hs[:,t]) if reset else hs[:,t]
        hs[:,t+1]=np.tanh(x[:,t]@p['X']+previous@p['R']+p['b'])
        pred[:,t]=sigmoid(hs[:,t+1]@p['O']+p['d'][0])
    return pred,hs


def gradients(p,x,target,mask):
    pred,hs=forward(p,x);normal=max(mask.sum(),1.)
    dl=(pred-target)*mask/normal
    grad={k:np.zeros_like(v) for k,v in p.items()};dh=np.zeros((len(x),H))
    for t in range(x.shape[1]-1,-1,-1):
        h=hs[:,t+1]
        grad['O']+=h.T@dl[:,t];grad['d'][0]+=dl[:,t].sum()
        dh=dh+dl[:,t,None]*p['O'][None,:]
        da=dh*(1-h*h)
        grad['X']+=x[:,t].T@da;grad['R']+=hs[:,t].T@da
        grad['b']+=da.sum(0);dh=da@p['R'].T
    return grad,pred


def fit(seed,batch_fn,steps=600):
    p=initial(seed);m={k:np.zeros_like(v) for k,v in p.items()}
    v={k:np.zeros_like(a) for k,a in p.items()};trace=[]
    for step in range(1,steps+1):
        x,y,mask=batch_fn(seed,step)
        grad,pred=gradients(p,x,y,mask)
        rate=.006 if step<=450 else .0015
        for k in p:
            m[k]=.9*m[k]+.1*grad[k];v[k]=.999*v[k]+.001*grad[k]**2
            p[k]-=rate*(m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.999**step))+1e-8)
        if step==1 or step%50==0:
            q=np.clip(pred,1e-9,1-1e-9)
            loss=-(mask*(y*np.log(q)+(1-y)*np.log(1-q))).sum()/max(mask.sum(),1)
            trace.append((step,float(loss)))
    assert all(np.isfinite(a).all() for a in p.values())
    return p,trace


def gradient_check(batch_fn):
    p=initial(999);x,y,mask=batch_fn(999,999,batch=5,time=7)
    grad,_=gradients(p,x,y,mask)
    def loss():
        q=np.clip(forward(p,x)[0],1e-12,1-1e-12)
        return -(mask*(y*np.log(q)+(1-y)*np.log(1-q))).sum()/mask.sum()
    for k in p:
        for ix in list(np.ndindex(p[k].shape))[:8]:
            old=p[k][ix];p[k][ix]=old+1e-5;high=loss()
            p[k][ix]=old-1e-5;low=loss();p[k][ix]=old
            assert abs((high-low)/2e-5-grad[k][ix])<2e-6,(k,ix)
