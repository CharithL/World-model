"""HCWM 3.45E-S. Learn a joint latent state, then intervene without refitting."""
import base64
import csv
from concurrent.futures import ProcessPoolExecutor
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import zlib

import numpy as np

SEEDS = range(8301, 8317)
I = np.eye(4)
MAP = np.array(list(product(range(4), repeat=4)))
TRIPLES = np.array(list(product(range(4), repeat=3)))
STEPS, BATCH, WIDTH = 1800, 128, 24
ROLES = ("world", "memory", "row0", "row1", "row2", "row3")


def rng(seed, role):
    return np.random.default_rng([34519, seed, role])


def write_csv(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def pack(path, params):
    serial = {}
    for k, v in params.items():
        a = np.ascontiguousarray(v)
        serial[k] = dict(dtype=a.dtype.str, shape=list(a.shape),
                         data=base64.b64encode(zlib.compress(a.tobytes(), 9)).decode("ascii"))
    path.write_text(json.dumps(serial, sort_keys=True, separators=(",", ":")) + "\n")


def init(g, recurrent):
    p = dict(A=g.normal(0, .16, (44, WIDTH)), b=np.zeros(WIDTH),
             C=g.normal(0, .2, (WIDTH, 64)), d=np.zeros(64),
             J=g.normal(0, .14, (64, 28)), k=np.zeros(28))
    if recurrent:
        p["T"] = np.linalg.qr(g.normal(size=(WIDTH, WIDTH)))[0] * .8
    return p


def encode(p, x):
    if "T" not in p:
        return [np.tanh(x @ p["A"] + p["b"])]
    h = np.zeros((len(x), WIDTH))
    states = []
    for sl in (slice(0, 4), slice(4, 8), slice(8, 44)):
        h = np.tanh(x[:, sl] @ p["A"][sl] + h @ p["T"] + p["b"])
        states.append(h)
    return states


def decode(p, z):
    h = np.tanh(z @ p["C"] + p["d"])
    return h, (h @ p["J"] + p["k"]).reshape(-1, 7, 4)


def predict(p, z):
    return decode(p, z)[1].argmax(2)


def gradient(p, x, y, mask):
    states = encode(p, x)
    h, logits = decode(p, states[-1])
    scores = np.exp(logits - logits.max(2, keepdims=True))
    scores /= scores.sum(2, keepdims=True)
    weights = mask[:, :, None] / mask.sum()
    labels = I[y]
    loss = -(weights * labels * np.log(scores)).sum()
    dl = ((scores - labels) * weights).reshape(len(x), -1)
    dh = (dl @ p["J"].T) * (1 - h*h)
    grad = dict(J=h.T @ dl, k=dl.sum(0), C=states[-1].T @ dh, d=dh.sum(0),
                A=np.zeros_like(p["A"]), b=np.zeros_like(p["b"]))
    dz = dh @ p["C"].T
    if "T" in p:
        grad["T"] = np.zeros_like(p["T"])
        for i, sl in reversed(list(enumerate((slice(0, 4), slice(4, 8), slice(8, 44))))):
            pre = dz * (1 - states[i]**2)
            grad["A"][sl] = x[:, sl].T @ pre
            grad["b"] += pre.sum(0)
            if i:
                grad["T"] += states[i-1].T @ pre
            dz = pre @ p["T"].T
    else:
        pre = dz * (1 - states[-1]**2)
        grad["A"] = x.T @ pre
        grad["b"] = pre.sum(0)
    return loss, grad


def test_gradients():
    g = rng(0, 90)
    x = g.normal(size=(6, 44))
    y = g.integers(4, size=(6, 7))
    mask = g.integers(2, size=y.shape).astype(bool)
    for rec in (False, True):
        p = init(g, rec)
        _, grads = gradient(p, x, y, mask)
        for k, a in p.items():
            for idx in g.choice(a.size, min(7, a.size), replace=False):
                v = a.flat[idx]
                a.flat[idx] = v + 1e-5
                hi = gradient(p, x, y, mask)[0]
                a.flat[idx] = v - 1e-5
                lo = gradient(p, x, y, mask)[0]
                a.flat[idx] = v
                assert abs((hi-lo)/2e-5 - grads[k].flat[idx]) < 1e-6, (k, idx)


def train(seed, rec, x, y, mask):
    p = init(rng(seed, 10 + int(rec)), rec)
    g = rng(seed, 12)
    first = {k: np.zeros_like(a) for k, a in p.items()}
    second = {k: np.zeros_like(a) for k, a in p.items()}
    trace = []
    for i in range(1, STEPS+1):
        idx = g.integers(len(x), size=BATCH)
        loss, grads = gradient(p, x[idx], y[idx], mask[idx])
        if i == 1 or i % 300 == 0:
            trace.append(dict(seed=seed, model="rnn" if rec else "joint", step=i, loss=loss))
        for k, a in p.items():
            m, v, grad = first[k], second[k], grads[k]
            m *= .9
            m += .1 * grad
            v *= .999
            v += .001 * grad**2
            a -= .006 * (m/(1-.9**i)) / (np.sqrt(v/(1-.999**i)) + 1e-8)
    assert all(np.isfinite(a).all() for a in p.values())
    return p, trace


class Agent:
    def __init__(self, seed):
        g = rng(seed, 1)
        self.code = np.linalg.qr(g.normal(size=(4, 4)))[0]
        self.swap = int(g.integers(2))
        # One delta update per code on each independently reset linear reader.
        self.weights = np.zeros((len(MAP), 4, 4))
        for i, h in enumerate(self.code):
            residual = I[MAP[:, i]] - h @ self.weights
            self.weights += h[None, :, None] * residual[:, None, :]
        assert np.array_equal((self.code @ self.weights).argmax(2), MAP)
        order = rng(seed, 2).permutation(256)
        self.seen, self.new = order[:192], order[192:]
        self.hidden = rng(seed, 3).integers(4, size=256)
        self.ext = rng(seed, 4).integers(256, size=(256, 4))

    def cases(self, part):
        maps = self.new if part == "new" else self.seen
        reps = 1 if part == "fit" else 4
        r = np.repeat(maps, len(TRIPLES)*reps)
        o, w, m = np.tile(TRIPLES, (len(maps)*reps, 1)).T
        q = self.hidden[r]
        allowed = (w != q) & (m != q)
        if part == "fit":
            e = self.train_ext
            return o[allowed], w[allowed], m[allowed], r[allowed], e
        e = self.ext[r, np.tile(np.repeat(np.arange(reps), len(TRIPLES)), len(maps))]
        ind = ~allowed if part == "seen" else np.ones(len(r), dtype=bool)
        return tuple(v[ind] for v in (o, w, m, r, e))

    def make_fit(self, seed):
        self.train_ext = rng(seed, 5).integers(256, size=192*4*3*3)
        cases = self.cases("fit")
        x, y = self.xy(*cases)
        hidden = self.hidden[cases[3]]
        # The second mask chooses one of the remaining three rows per history.
        second = (hidden + rng(seed, 6).integers(1, 4, size=len(x))) % 4
        mask = np.ones(y.shape, dtype=bool)
        mask[np.arange(len(x)), 2+hidden] = False
        mask[np.arange(len(x)), 2+second] = False
        assert (mask.sum(1) == 5).all()
        return cases, x, y, mask

    def xy(self, o, w, m, r, e):
        # O initializes memory. A missed write leaves O, a valid or corrupt write stores M.
        h = self.code[o].copy()
        update = (o != m) | (m == w)
        h[update] = self.code[m[update]]
        a, b = self.weights[r], self.weights[e]
        banks = (b, a) if self.swap else (a, b)
        x = np.column_stack((I[o], h, I[w], *(v.reshape(len(w), 16) for v in banks)))
        current = np.einsum("bi,bij->bj", h, a).argmax(1)
        panel = (self.code @ a).argmax(2)
        after = np.einsum("bi,bij->bj", self.code[w], a).argmax(1)
        y = np.column_stack((w, current, panel, after))
        assert np.array_equal(current, MAP[r, m]) and np.array_equal(after, MAP[r, w])
        return x, y


def rates(cases, y, pred):
    o, w, m, r, e = cases
    is_false = m != w
    stale = is_false & (o == m)
    never = is_false & (o != m)
    changed = y[:, 1] != y[:, 6]
    decision = pred[:, 1] != pred[:, 6]
    ok = y == pred
    return dict(world=ok[:, 0].mean(), current=ok[:, 1].mean(),
                stale=ok[stale, 1].mean(), never=ok[never, 1].mean(),
                stale_both=ok[stale, :2].all(1).mean(), never_both=ok[never, :2].all(1).mean(),
                panel=ok[:, 2:6].mean(), full_panel=ok[:, 2:6].all(1).mean(),
                rewrite=ok[:, 6].mean(), repair=(decision == changed).mean(),
                detect_change=decision[changed].mean(), respect_collision=(~decision[is_false & ~changed]).mean(),
                joint=ok.all(1).mean())


def flag_bound(cases, y):
    o, w, m, r, e = cases
    _, group = np.unique(np.column_stack((o, w, r, e, m != w)), axis=0, return_inverse=True)
    counts = np.bincount(4*group.ravel()+y[:, 1]).reshape(-1, 4)
    return counts.max(1).sum() / len(y)


def reward_fit(seed, x, y, mask):
    # One random proposal for each visible counterfactual, binary reward only.
    # The same design estimates both banks simultaneously, without a bank label.
    proposal = rng(seed, 7).integers(4, size=(len(x), 4))
    betas = []
    banks = x[:, 12:].reshape(len(x), 8, 4)
    for j in range(4):
        rows = np.flatnonzero(mask[:, 2+j])
        choices = proposal[rows, j]
        features = banks[rows, :, choices]
        paid = (choices == y[rows, 2+j]).astype(float)
        betas.append(np.linalg.lstsq(features, paid, rcond=None)[0])
    return np.array(betas)


def assemble(w, m, panel):
    idx = np.arange(len(w))
    return np.column_stack((w, panel[idx, m], panel, panel[idx, w]))


def reward_predict(beta, x):
    bank = x[:, 12:].reshape(len(x), 8, 4)
    panel = (beta @ bank).argmax(2)
    # Resolve the operative bank from the fitted coefficients, without using the agent's slot.
    code = max((beta[:, :4], beta[:, 4:]), key=np.linalg.norm)
    return assemble(x[:, 8:12].argmax(1), (x[:, 4:8] @ code.T).argmax(1), panel)


def lookup_fit(cases, y, mask):
    # An exact-context table with a per-head empirical majority fallback.
    table = np.full((256, 4, 4, 7), -1, dtype=np.int16)
    o, w, m, r, e = cases
    for j in range(7):
        keep = mask[:, j]
        table[:, :, :, j] = np.bincount(y[keep, j], minlength=4).argmax()
        table[r[keep], w[keep], m[keep], j] = y[keep, j]
    return table


def controls(agent, cases, x, table, beta):
    o, w, m, r, e = cases
    a = x[:, 12:].reshape(-1, 2, 4, 4)[:, agent.swap]
    other = x[:, 12:].reshape(-1, 2, 4, 4)[:, 1-agent.swap]
    decoded = (x[:, 4:8] @ agent.code.T).argmax(1)
    panel = (agent.code @ a).argmax(2)
    identity = np.tile(np.arange(4), (len(w), 1))
    current = np.einsum("bi,bij->bj", x[:, 4:8], a).argmax(1)
    return dict(factorized=assemble(w, decoded, panel), reward=reward_predict(beta, x),
                flat=table[r, w, m].astype(int), copy=assemble(w, decoded, identity),
                old=assemble(w, o, panel), world_only=assemble(w, w, panel),
                one_content=assemble(w, decoded, np.repeat(current[:, None], 4, axis=1)),
                external=assemble(w, decoded, (agent.code @ other).argmax(2)))

def probe(seed, agent, p, train_cases, train_x, train_y, mask, cases, x, y, beta, params):
    train_z = encode(p, train_x)[-1]
    z = encode(p, x)[-1]
    base = predict(p, z)
    o, w, m, r, e = cases
    result = []
    g = rng(seed, 20)
    for i, name in enumerate(ROLES):
        train_label = (train_cases[1], train_cases[2])[i] if i < 2 else train_y[:, i]
        label = (w, m)[i] if i < 2 else y[:, i]
        keep = np.ones(len(train_z), dtype=bool) if i < 2 else mask[:, i]
        mu = train_z[keep].mean(0)
        zc = train_z[keep] - mu
        target = I[train_label[keep]]
        bias = target.mean(0)
        b = np.linalg.solve(zc.T @ zc + .001*np.eye(WIDTH), zc.T @ (target-bias))
        u = np.linalg.svd(b, full_matrices=False)[0][:, :3]
        random = np.linalg.qr(g.normal(size=(WIDTH, 3)))[0]
        params.update({name+"_center": mu, name+"_probe": b, name+"_bias": bias,
                       name+"_space": u, name+"_random": random})
        decoded = ((z-mu) @ b + bias).argmax(1)
        donor = list(cases)
        if i < 2:
            donor[1+i] = (label+1) % 4
        else:
            new_map = MAP[r].copy()
            new_map[:, i-2] = (new_map[:, i-2]+1) % 4
            donor[3] = new_map @ np.array([64, 16, 4, 1])
        xd, yd = agent.xy(*donor)
        zd = encode(p, xd)[-1]
        direct = predict(p, zd)
        edit = predict(p, z + ((zd-z) @ u) @ u.T)
        sham = predict(p, z + ((zd-z) @ random) @ random.T)
        cut = predict(p, z - ((z-mu) @ u) @ u.T)
        random_cut = predict(p, z - ((z-mu) @ random) @ random.T)
        moved = yd != y
        # Require every changed answer to be correct and every protected answer stable.
        changed_ok = lambda a: ((a == yd) | ~moved).all(1).mean()
        stable = lambda a: ((a == base) | moved).all(1).mean()
        primary = i
        affected = moved[:, primary]
        assert affected.any()
        acc = lambda a: (a[affected, primary] == y[affected, primary]).mean()
        # Deleting M may affect the current query even if the rotated value gave a collision.
        protected = np.ones_like(y, dtype=bool)
        protected[:, primary] = False
        if i == 0:
            protected[:, 6] = False
        elif i >= 2:
            protected[m == i-2, 1] = False
            protected[w == i-2, 6] = False
        cut_stable = ((cut == base) | ~protected).all(1).mean()
        rb = reward_predict(beta, xd)
        result.append(dict(seed=seed, role=name, cases=len(y), changed_primary=affected.sum(),
                           decode=(decoded == label).mean(), input_full=(direct == yd).all(1).mean(),
                           input_changed=changed_ok(direct), input_stable=stable(direct),
                           transplant_full=(edit == yd).all(1).mean(),
                           transplant_changed=changed_ok(edit), transplant_stable=stable(edit),
                           transplant_primary=(edit[affected, primary] == yd[affected, primary]).mean(),
                           random_primary=(sham[affected, primary] == yd[affected, primary]).mean(),
                           transplant_gain=(edit[affected, primary] == yd[affected, primary]).mean()
                           - (sham[affected, primary] == yd[affected, primary]).mean(),
                           intact_primary=acc(base), cut_primary=acc(cut), random_cut_primary=acc(random_cut),
                           loss=acc(base)-acc(cut), specific_loss=acc(random_cut)-acc(cut),
                           cut_stable=cut_stable, reward_full=(rb == yd).all(1).mean()))
    rotated = ((MAP[e]+1) % 4) @ np.array([64, 16, 4, 1])
    xe, ye = agent.xy(o, w, m, r, rotated)
    assert np.array_equal(ye, y) and (rotated != e).all()
    ext = (predict(p, encode(p, xe)[-1]) == base).all(1).mean()
    rext = (reward_predict(beta, xe) == reward_predict(beta, x)).all(1).mean()
    return result, ext, rext


def one(arg):
    out, seed = arg
    agent = Agent(seed)
    fit, tx, ty, mask = agent.make_fit(seed)
    joint, traces = train(seed, False, tx, ty, mask)
    rnn, detail = train(seed, True, tx, ty, mask)
    traces += detail
    beta = reward_fit(seed, tx, ty, mask)
    table = lookup_fit(fit, ty, mask)
    params = dict(code=agent.code, weights=agent.weights, operative_slot=np.array([agent.swap]),
                  seen=agent.seen, new=agent.new, hidden=agent.hidden, eval_external=agent.ext,
                  fit_external=agent.train_ext, fit_mask=mask, reward=beta, table=table)
    for name, model in (("joint", joint), ("rnn", rnn)):
        params.update({name+"_"+k: a for k, a in model.items()})
    scores = []
    values = dict(seed=seed)
    for part in ("seen", "new"):
        cases = agent.cases(part)
        o, w, m, r, e = cases
        x, y = agent.xy(*cases)
        assert len(y) == (21504 if part == "seen" else 16384)
        models = dict(joint=predict(joint, encode(joint, x)[-1]),
                      rnn=predict(rnn, encode(rnn, x)[-1]), **controls(agent, cases, x, table, beta))
        assert np.array_equal(models["factorized"], y)
        for name, pred in models.items():
            metrics = rates(cases, y, pred)
            hidden_q = 2 + agent.hidden[r]
            hval = (pred[np.arange(len(y)), hidden_q] == y[np.arange(len(y)), hidden_q]).mean()
            scores.append(dict(seed=seed, part=part, model=name, cases=len(y),
                               stale_n=((m != w) & (o == m)).sum(),
                               never_n=((m != w) & (o != m)).sum(),
                               collision_n=((m != w) & (y[:, 1] == y[:, 6])).sum(),
                               changed_n=(y[:, 1] != y[:, 6]).sum(), designated_row=hval, **metrics))
            if name == "joint":
                if part == "seen":
                    values.update(held_query=hval, held_joint=metrics["joint"])
                else:
                    values.update(metrics)
            if part == "new" and name in ("rnn", "reward", "factorized", "copy", "flat", "external"):
                values[name+"_joint"] = metrics["joint"]
                values[name+"_current"] = metrics["current"]
    values["flag_bound"] = flag_bound(cases, y)
    edits, ext, rext = probe(seed, agent, joint, fit, tx, ty, mask, cases, x, y, beta, params)
    values.update(external_stable=ext, reward_stable=rext)
    for field in ("decode", "input_full", "input_changed", "input_stable", "transplant_full",
                  "transplant_changed", "transplant_stable", "transplant_primary", "transplant_gain",
                  "loss", "specific_loss", "cut_stable", "reward_full"):
        values["min_"+field] = min(rec[field] for rec in edits)
    pack(out / f"parameters{seed}.json", params)
    record = dict(scores=scores, interventions=edits, trace=traces, metrics=values)
    # Store a complete seed checkpoint even if a later seed is interrupted.
    (out / f"seed{seed}.json").write_text(json.dumps(record, sort_keys=True,
            default=lambda v: v.item(), separators=(",", ":")) + "\n")
    return record


def criteria(v):
    return {
        "world_and_both_histories": min(v["world"]-.99, v["stale_both"]-.95, v["never_both"]-.95) >= 0,
        "current_and_full_panel": v["current"] >= .95 and v["full_panel"] >= .90,
        "held_combinations": v["held_query"] >= .95 and v["held_joint"] >= .90,
        "repair_and_collisions": v["rewrite"] >= .95 and min(v["detect_change"], v["respect_collision"]) >= .93,
        "all_seven": v["joint"] >= .90,
        "flag_copy_flat_external": v["current"] - max(v["flag_bound"], v["copy_current"],
            v["flat_current"], v["external_current"]) >= .15,
        "train_only_decoders": v["min_decode"] >= .95,
        "input_selectivity": v["min_input_full"] >= .90 and v["min_input_changed"] >= .95
            and v["min_input_stable"] >= .98 and v["external_stable"] >= .99,
        "transplant": v["min_transplant_full"] >= .90 and v["min_transplant_primary"] >= .95
            and v["min_transplant_changed"] >= .95 and v["min_transplant_stable"] >= .98,
        "rank_matched_control": v["min_transplant_gain"] >= .40,
        "necessity": v["min_loss"] >= .30 and v["min_specific_loss"] >= .25,
        "ablation_exclusivity": v["min_cut_stable"] >= .95,
    }


def main(out, jobs):
    out.mkdir(parents=True, exist_ok=False)
    print("Python", sys.version.split()[0], "NumPy", np.__version__)
    test_gradients()
    print("Gradient checks passed")
    records = []
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for rec in pool.map(one, [(out, s) for s in SEEDS]):
            records.append(rec)
            v = rec["metrics"]
            print(v["seed"], "joint", v["joint"], "reward", v["reward_joint"],
                  "stale", v["stale_both"], "never", v["never_both"])
    for key in ("scores", "interventions", "trace"):
        write_csv(out / (key+".csv"), [row for rec in records for row in rec[key]])
    vs = [rec["metrics"] for rec in records]
    write_csv(out / "metrics.csv", vs)
    dec = []
    for v in vs:
        tests = criteria(v)
        dec.append(dict(seed=v["seed"], **{k: int(ok) for k, ok in tests.items()},
                        all_primary=int(all(tests.values())),
                        reward_sufficient=int(min(v["reward_joint"], v["min_reward_full"], v["reward_stable"]) >= .99),
                        recurrent_behavior=int(v["rnn_joint"] >= .90)))
    write_csv(out / "decisions.csv", dec)
    checks = []
    for key in list(dec[0])[1:]:
        count = sum(d[key] for d in dec)
        checks.append(dict(criterion=key, seeds=count, required=12, met=int(count >= 12)))
        print(key, count, "of", len(dec))
    write_csv(out / "checks.csv", checks)
    write_csv(out / "summary.csv", [dict(metric=k, mean=np.mean([v[k] for v in vs]),
                                         low=min(v[k] for v in vs), high=max(v[k] for v in vs))
                                    for k in list(vs[0])[1:]])
    with (out / "manifest.sha256").open("w") as f:
        for path in sorted(out.iterdir()):
            if path.name != "manifest.sha256":
                print(hashlib.sha256(path.read_bytes()).hexdigest(), " " + path.name, file=f)
    print("manifest", hashlib.sha256((out / "manifest.sha256").read_bytes()).hexdigest())


if __name__ == "__main__":
    main(Path(sys.argv[1]), int(sys.argv[2]))
