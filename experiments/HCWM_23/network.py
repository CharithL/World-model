"""16-unit recurrent predictors. No autograd or hidden simulator access."""
import numpy as np

H = 16


def init(keys, seed, supervised=False):
    r = np.random.default_rng(seed)
    # R, event embedding after feedback, output weights, output bias
    rows = 3 if supervised else 3*keys
    return [r.normal(size=(H,H))*(.72/H**.5),
            r.normal(size=(6*keys,H))*.20,
            r.normal(size=(rows,H))*.10,
            np.full(rows, 0. if supervised else -1.4)]


def step(net, h, key, act, err):
    return np.tanh(h @ net[0] + net[1][6*key + 2*act + err])


def history(net, key, act, err):
    h = np.zeros((len(key), H))
    for d,a,e in zip(key.T,act.T,err.T):
        h = step(net,h,d,a,e)
    return h


def forecast(net,h,key):
    j = key[:,None]*3 + np.arange(3)
    return 1/(1+np.exp(-np.einsum('ij,ikj->ik',h,net[2][j])-net[3][j]))


def aggregate(ids,x,n):
    ix = ids[:,None]*H + np.arange(H)
    return np.bincount(ix.ravel(), weights=x.ravel(), minlength=n*H).reshape(n,H)


def loss_grad(net,key,act,err,state=None,grad=True):
    """Teacher forcing on randomized actions. All outputs precede feedback."""
    R,E,V,b = net
    batch,t = key.shape
    n = t*batch
    y = 3*key.T+act.T
    evt = 2*y+err.T
    h = np.zeros((t,batch,H))
    for k in range(t-1):
        h[k+1] = np.tanh(h[k] @ R + E[evt[k]])
    flat = h.reshape(n,H)
    if state is None:
        row = y.ravel()
        target = err.T.ravel()
        w = V[row]
        logits = np.einsum('ij,ij->i',flat,w)+b[row]
        loss = np.mean(np.logaddexp(0,logits)-target*logits)
        if not grad:
            return loss
        dl = (1/(1+np.exp(-logits))-target)/n
        dV = aggregate(row,flat*dl[:,None],len(V))
        db = np.bincount(row,weights=dl,minlength=len(b))
        dh = (w*dl[:,None]).reshape(t,batch,H)
    else:
        # Reference arm only. Current-state labels never enter a recurrence.
        target = state.T.ravel()
        logits = flat @ V.T + b
        prob = np.exp(logits-logits.max(axis=1,keepdims=True))
        prob /= prob.sum(axis=1,keepdims=True)
        loss = -np.log(prob[np.arange(n),target]).mean()
        if not grad:
            return loss
        prob[np.arange(n),target] -= 1
        dl = prob/n
        dV = dl.T @ flat
        db = dl.sum(axis=0)
        dh = (dl @ V).reshape(t,batch,H)
    dz = np.empty_like(h[1:])
    for k in range(t-1,0,-1):
        dz[k-1] = dh[k]*(1-h[k]*h[k])
        dh[k-1] += dz[k-1] @ R.T
    dR = flat[:-batch].T @ dz.reshape(-1,H)
    dE = aggregate(evt[:-1].ravel(),dz.reshape(-1,H),len(E))
    return loss,[dR,dE,dV,db]


def fit(key, act, err, keys, seed, state=None):
    assert len(key)==320*128 and key.max()<keys
    net = init(keys,seed,state is not None)
    m,v = [[np.zeros_like(x) for x in net] for _ in range(2)]
    trace = []
    for i in range(1,321):
        sl = slice(128*(i-1),128*i)
        loss,gs = loss_grad(net,key[sl],act[sl],err[sl],None if state is None else state[sl])
        trace.append(loss)
        lr = .012 if i<=240 else .004
        for x,u,w,g in zip(net,m,v,gs):
            u *= .9
            u += .1*g
            w *= .999
            w += .001*g*g
            x -= lr*(u/(1-.9**i))/(np.sqrt(w/(1-.999**i))+1.e-8)
    assert np.isfinite(trace).all()
    return net,np.array(trace)


def check():
    r = np.random.default_rng(230)
    key,act,err,s = [r.integers(n,size=(8,6)) for n in (4,3,2,3)]
    for label in (None,s):
        net = init(4,161,label is not None)
        f = lambda: loss_grad(net,key,act,err,label,False)
        _, grads = loss_grad(net,key,act,err,label)
        for x,g in zip(net,grads):
            vec = r.normal(size=x.shape)
            keep = x.copy()
            x[:] = keep+1.e-6*vec
            plus = f()
            x[:] = keep-1.e-6*vec
            minus = f()
            x[:] = keep
            assert abs((plus-minus)/2.e-6-(g*vec).sum()) < 1.e-7
        if label is None:
            one = history(net,key[:,:-1],act[:,:-1],err[:,:-1])
            q = forecast(net,one,key[:,-1])[np.arange(len(key)),act[:,-1]]
            end = np.where(err[:,-1],-np.log(q),-np.log1p(-q)).mean()
            first = loss_grad(net,key[:,:-1],act[:,:-1],err[:,:-1],grad=False)
            assert abs(6*f()-5*first-end)<1.e-10
