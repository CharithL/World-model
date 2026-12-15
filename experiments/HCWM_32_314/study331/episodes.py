"""Common random numbers for a 2 x 2 intervention on the source of apparent flips."""
from dataclasses import dataclass
import numpy as np
from study325.data import N, I, read
from study326.study import action

T = 48
STEPS = np.arange(T + 1)
HISTORY = STEPS[:-1]
FIRST, LAST = 16, 28
TRAIN, TEST = (.25, .04), (.32, .025)
ORDER = 4330000


@dataclass
class Data:
    signals: np.ndarray
    response: np.ndarray
    cue: np.ndarray
    route: dict
    change: np.ndarray
    obs: tuple
    task: np.ndarray
    outcomes: np.ndarray
    late: np.ndarray

    def past(self, path):
        return self.response[I[:, None], HISTORY, path[:, :-1]]

    def evidence(self, path):
        return (self.past(path)[:, -16:], self.cue[:, -17:], *self.obs[2:])


def draw(folder, pair):
    # Use the established reader only for channel order, fixed value features and outcomes.
    obs, y, partner, task, _, original = read(folder, pair, ORDER)
    training = pair < 4
    assert np.isin(task, [0, 3, 4] if training else [1, 2]).all()
    order = np.random.default_rng(ORDER + pair).integers(2, size=(N, 1)) ^ np.arange(2)
    trace = np.stack([np.fromfile(folder / f'{31101+2*pair+k}.trace', 'f').reshape(N, T, 5)
                      for k in range(2)], axis=1)
    trace = trace[I[:, None], order].transpose(0, 2, 1, 3)
    scores, response = trace[..., :3].copy(), 2 * trace[..., 3:] - 1
    assert np.isfinite(trace).all() and np.array_equal(action(scores), response)
    assert np.array_equal(obs[0], response[I[:, None], HISTORY[-16:], original[:, :16]])
    outcomes = np.stack([y, partner], axis=1)[I[:, None], original[:, -1:] ^ np.arange(2)]

    rng = np.random.default_rng(4340000 + pair)
    fast, slow = TRAIN if training else TEST
    high = rng.random((N, T+1)) < fast
    low = rng.random((N, T+1)) < slow
    high[:, 0] = low[:, 0] = False
    parity = (high ^ low).cumsum(1) % 2 ^ rng.integers(2, size=(N, 1))
    command = 2 * rng.integers(2, size=(N, T+1)) - 1
    cue = np.stack([command, command * (1 - 2*parity)], axis=2).astype('f')
    anchor = rng.integers(2, size=(N, 1))
    change = rng.integers(FIRST, LAST+1, size=N)
    route = {}
    if training:
        # Symmetric, unannounced regime hazard. Zero or multiple changes are possible.
        flips = rng.random((N, T+1)) < .04
        flips[:, 0] = rng.integers(2, size=N)
        body_fast = flips.cumsum(1) % 2 == 0
        route['train'] = np.where(body_fast, high, low).cumsum(1) % 2 ^ anchor
    else:
        # Anchor both latent bits immediately before the change. The anchor is uniform.
        for key in ('BB', 'SS', 'BS', 'SB'):
            body_fast = np.where(STEPS < change[:, None], key[0] == 'B', key[1] == 'B')
            walk = np.where(body_fast, high, low).cumsum(1) % 2
            path = walk ^ walk[I, change-1, None] ^ anchor
            polarity = parity ^ path
            assert np.array_equal(np.diff(polarity, axis=1) != 0, np.where(body_fast, low, high)[:, 1:])
            assert np.array_equal(command * (1-2*(path ^ polarity)), cue[:, :, 1])
            route[key] = path
        for key in ('BS', 'SB'):
            same_start = route[key[0]*2]
            same_end = route[key[1]*2]
            assert np.array_equal(route[key], np.where(STEPS < change[:, None], same_start, same_end))
    # Post-change evidence count for evaluation only. Independent of which channel acted.
    informative = np.any(response[:, :, 0] != response[:, :, 1], axis=2)
    count = (informative & (HISTORY >= change[:, None])).cumsum(1)
    late = np.where(count[:, -1] >= 6, (count == 6).argmax(1)+1, -1)
    return Data(scores, response, cue, route, change, obs, task, outcomes, late)
