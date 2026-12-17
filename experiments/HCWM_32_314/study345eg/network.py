"""Small selected-action value network."""
import numpy as np

H=48


def rng(seed,role):
    return np.random.default_rng([34507,seed,role])


def initial(seed,role,inputs,outputs=3):
    g=rng(seed,role)
    def matrix(n,m):
        return g.normal(0,(2/(n+m))**.5,(n,m)).astype('f')
    return dict(X=matrix(inputs,H),b=np.zeros(H,'f'),
                R=matrix(H,H),O=matrix(H,outputs),d=np.zeros(outputs,'f'))


def forward(p,x):
    h=np.tanh(x@p['X']+p['b'])
    z=np.tanh(h@p['R']+p['b'])
    return z@p['O']+p['d']


def gradients(p,x,action,target):
    h=np.tanh(x@p['X']+p['b'])
    z=np.tanh(h@p['R']+p['b'])
    value=z@p['O']+p['d']
    error=np.zeros_like(value)
    error[np.arange(len(action)),action]=(value[np.arange(len(action)),action]-target)/len(action)
    dz=(error@p['O'].T)*(1-z*z)
    dh=(dz@p['R'].T)*(1-h*h)
    return dict(X=x.T@dh,b=(dh+dz).sum(0),R=h.T@dz,O=z.T@error,d=error.sum(0))


def fit(p0,x,action,target,steps,seed,role):
    p={k:v.copy() for k,v in p0.items()}
    m={k:np.zeros_like(v) for k,v in p.items()}
    v={k:np.zeros_like(a) for k,a in p.items()}
    g=rng(seed,role)
    for t in range(1,steps+1):
        ix=g.integers(len(action),size=256)
        grad=gradients(p,x[ix],action[ix],target[ix])
        rate=.006 if t<=steps*.8 else .0015
        for k in p:
            m[k]=.9*m[k]+.1*grad[k]
            v[k]=.999*v[k]+.001*grad[k]**2
            p[k]-=rate*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
    assert all(np.isfinite(a).all() for a in p.values())
    return p


def gradient_check():
    p={k:v.astype(float) for k,v in initial(999,98,8).items()}
    g=rng(999,99);x=g.normal(size=(11,8));a=np.arange(11)%3;t=g.normal(size=11)
    def loss():
        e=forward(p,x)[np.arange(11),a]-t
        return np.mean(e*e)/2
    grad=gradients(p,x,a,t)
    for k in p:
        for ix in np.ndindex(p[k].shape):
            old=p[k][ix];p[k][ix]=old+1e-5;high=loss()
            p[k][ix]=old-1e-5;low=loss();p[k][ix]=old
            assert abs((high-low)/2e-5-grad[k][ix])<2e-7
