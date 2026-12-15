"""An online gated selector trained solely on the realized two-dimensional response."""
import numpy as np
from scipy.special import expit

WIDTH = 16
PAIRS = np.triu_indices(7, 1)


def decode(scores, decoder):
    a, b, c, d = decoder
    hidden = np.tanh(np.tanh(scores.reshape(-1, 3)) @ a + b)
    return np.tanh(hidden @ c + d).reshape(*scores.shape[:-1], 2)


def features(tag, past, forecasts):
    # The learner sees only agreement, the observed response and the frozen decoder outputs.
    n, steps, _ = past.shape
    raw = np.concatenate([tag[:, :steps, None], past, forecasts.reshape(n, steps, 4)], axis=2)
    a, b = PAIRS
    return np.concatenate([raw, raw[:, :, a] * raw[:, :, b]], axis=2)


class Tracker:
    def __init__(self, seed):
        rng = np.random.default_rng(seed)
        r = lambda dims, scale: rng.normal(0, scale, dims).astype('f')
        self.w = [r((28, 2*WIDTH), .17), r((WIDTH, 2*WIDTH), .2),
                  np.r_[np.zeros(WIDTH), np.linspace(-2, 2, WIDTH)].astype('f'),
                  r((WIDTH, 2), .12), np.zeros(2, 'f')]
        self.m = [np.zeros_like(w) for w in self.w]
        self.v = [np.zeros_like(w) for w in self.w]
        self.step = 0

    def save(self, path):
        np.savez(path, **{f'w{i}': w for i, w in enumerate(self.w)})

    @classmethod
    def load(cls, path):
        net = cls(0)
        with np.load(path) as f:
            net.w = [f[f'w{i}'] for i in range(5)]
        return net

    def stream(self, x, initial=None, trace=False):
        a, b, c = self.w[:3]
        n, steps, _ = x.shape
        h = np.zeros((n, WIDTH), x.dtype) if initial is None else initial
        states = [h]
        cache = []
        drive = (x.reshape(-1, 28) @ a + c).reshape(n, steps, 2*WIDTH)
        for u in drive.transpose(1, 0, 2):
            s = u + h @ b
            y, z = np.tanh(s[:, :WIDTH]), expit(s[:, WIDTH:])
            h = h + z * (y - h)
            if trace:
                states.append(h)
                cache.append((y, z))
        return (np.stack(states, axis=1), cache) if trace else h

    def query(self, h, tag):
        output = h @ self.w[3] + self.w[4]
        return np.tanh(output[..., 0] + output[..., 1] * tag)

    def gradient(self, tag, past, forecasts):
        n, length, _ = past.shape
        x = features(tag, past, forecasts)
        states, cache = self.stream(x[:, :-1], trace=True)
        # State t contains only observations strictly before t.
        tag = tag[:, :length]
        gate = self.query(states, tag)
        half = .5 * (forecasts[:, :, 0] - forecasts[:, :, 1])
        prediction = forecasts.mean(2) + gate[..., None] * half
        err = prediction - past
        loss = .5 * np.sum(err.astype(float)**2) / (n*length)
        dg = (err * half).sum(-1) * (1-gate**2) / (n*length)
        dy = np.stack([dg, dg*tag], axis=2)
        direct = dy @ self.w[3].T
        d = direct[:, -1]
        dx = np.empty((n, length-1, 2*WIDTH), dtype=x.dtype)
        for t in range(length-2, -1, -1):
            y, z = cache[t]
            dx[:, t, :WIDTH] = d * z * (1-y*y)
            dx[:, t, WIDTH:] = d * (y-states[:, t]) * z * (1-z)
            d = direct[:, t] + d*(1-z) + dx[:, t] @ self.w[1].T
        ds = dx.reshape(-1, 2*WIDTH)
        grads = [x[:, :-1].reshape(-1, 28).T @ ds, states[:, :-1].reshape(-1, WIDTH).T @ ds,
                 ds.sum(0), states.reshape(-1, WIDTH).T @ dy.reshape(-1, 2), dy.sum((0, 1))]
        return loss, grads, prediction

    def update(self, tag, past, forecasts, lr):
        loss, grads, _ = self.gradient(tag, past, forecasts)
        self.step += 1
        rate = lr * np.sqrt(1 - .999**self.step) / (1 - .9**self.step)
        for j, grad in enumerate(grads):
            self.m[j] = .9*self.m[j] + .1*grad
            self.v[j] = .999*self.v[j] + .001*grad*grad
            self.w[j] -= rate*self.m[j] / (np.sqrt(self.v[j]) + 1.e-7)
        return loss
