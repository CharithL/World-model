"""Two time steps. Only the payoff on the sampled button enters the gradient."""
import numpy as np

H = 16
I4 = np.eye(4, dtype=np.float32)


def rng(seed, role):
    return np.random.default_rng([34502, seed, role])


def initial(seed, role, inputs, cues):
    g = rng(seed, role)
    def mat(n, m):
        return g.normal(0, (2 / (n + m)) ** .5, (n, m)).astype('f')
    return dict(X=mat(inputs, H), b=np.zeros(H, 'f'), R=mat(H, H),
                C=mat(cues, H), O=mat(H, 4), d=np.zeros(4, 'f'))


def forward(p, x, q):
    h = np.tanh(x @ p['X'] + p['b'])
    z = np.tanh(h @ p['R'] + p['C'][q] + p['b'])
    logits = z @ p['O'] + p['d']
    return h, z, 1 / (1 + np.exp(-np.clip(logits, -60, 60)))


def gradients(p, x, q, button, reward):
    h, z, prob = forward(p, x, q)
    row = np.arange(len(q))
    err = np.zeros_like(prob)
    err[row, button] = (prob[row, button] - reward) / len(q)
    dz = (err @ p['O'].T) * (1 - z*z)
    dh = (dz @ p['R'].T) * (1 - h*h)
    dc = np.zeros_like(p['C'])
    np.add.at(dc, q, dz)
    return dict(X=x.T @ dh, b=(dh+dz).sum(0), R=h.T @ dz,
                C=dc, O=z.T @ err, d=err.sum(0))


def fit(p0, x, q, button, reward, steps, seed, role):
    p = {k: v.copy() for k, v in p0.items()}
    m = {k: np.zeros_like(v) for k, v in p.items()}
    v = {k: np.zeros_like(a) for k, a in p.items()}
    g = rng(seed, role)
    for t in range(1, steps+1):
        i = g.integers(len(q), size=192)
        grad = gradients(p, x[i], q[i], button[i], reward[i])
        eta = .012 if t <= steps*.8 else .003
        for k in p:
            m[k] = .9*m[k] + .1*grad[k]
            v[k] = .999*v[k] + .001*grad[k]**2
            p[k] -= eta * (m[k]/(1-.9**t)) / (np.sqrt(v[k]/(1-.999**t)) + 1e-8)
    if not all(np.isfinite(a).all() for a in p.values()):
        raise ArithmeticError('nonfinite parameters')
    return p


def gradient_check():
    p = {k: a.astype(float) for k, a in initial(1000, 99, 8, 2).items()}
    x = rng(1000, 98).normal(size=(9, 8))
    q, a, y = (np.arange(9) % n for n in (2, 4, 2))
    def loss():
        prob = forward(p, x, q)[2][np.arange(9), a]
        return -np.mean(y*np.log(prob)+(1-y)*np.log1p(-prob))
    grad = gradients(p, x, q, a, y)
    for k in p:
        for ix in np.ndindex(p[k].shape):
            old = p[k][ix]
            p[k][ix] = old+1e-5
            high = loss()
            p[k][ix] = old-1e-5
            low = loss()
            p[k][ix] = old
            assert abs((high-low)/2e-5-grad[k][ix]) < 1e-7
