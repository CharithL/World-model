"""Two-stage action-value network trained only on the chosen action."""
import numpy as np

H = 24


def rng(seed, role):
    return np.random.default_rng([34505, seed, role])


def initial(seed, role, inputs=40, late=9):
    g = rng(seed, role)
    def matrix(n, m):
        return g.normal(0, (2/(n+m))**.5, (n, m)).astype('f')
    return dict(X=matrix(inputs, H), b=np.zeros(H, 'f'), R=matrix(H, H),
                L=matrix(late, H), O=matrix(H, 2), d=np.zeros(2, 'f'))


def forward(p, x, late):
    h = np.tanh(x@p['X'] + p['b'])
    z = np.tanh(h@p['R'] + late@p['L'] + p['b'])
    return h, z, z@p['O'] + p['d']


def gradients(p, x, late, action, reward):
    h, z, value = forward(p, x, late)
    row = np.arange(len(action))
    error = np.zeros_like(value)
    error[row, action] = (value[row, action]-reward)/len(action)
    dz = (error@p['O'].T)*(1-z*z)
    dh = (dz@p['R'].T)*(1-h*h)
    return dict(X=x.T@dh, b=(dh+dz).sum(0), R=h.T@dz,
                L=late.T@dz, O=z.T@error, d=error.sum(0))


def fit(p0, x, late, action, reward, steps, seed, role):
    p = {k: v.copy() for k, v in p0.items()}
    m = {k: np.zeros_like(v) for k, v in p.items()}
    v = {k: np.zeros_like(a) for k, a in p.items()}
    g = rng(seed, role)
    for t in range(1, steps+1):
        ix = g.integers(len(action), size=256)
        grad = gradients(p, x[ix], late[ix], action[ix], reward[ix])
        rate = .008 if t <= steps*.8 else .002
        for k in p:
            m[k] = .9*m[k] + .1*grad[k]
            v[k] = .999*v[k] + .001*grad[k]**2
            p[k] -= rate*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
    assert all(np.isfinite(a).all() for a in p.values())
    return p


def gradient_check():
    p = {k: v.astype(float) for k, v in initial(199, 91, 7, 5).items()}
    g = rng(199, 92)
    x, late = g.normal(size=(11, 7)), g.normal(size=(11, 5))
    action, reward = np.arange(11)%2, g.normal(size=11)
    def loss():
        value = forward(p, x, late)[2][np.arange(11), action]
        return np.mean((value-reward)**2)/2
    grad = gradients(p, x, late, action, reward)
    for k in p:
        for index in np.ndindex(p[k].shape):
            old = p[k][index]
            p[k][index] = old+1e-5
            high = loss()
            p[k][index] = old-1e-5
            low = loss()
            p[k][index] = old
            assert abs((high-low)/2e-5-grad[k][index]) < 2e-7
