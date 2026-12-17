"""E-T. Diagnostics on frozen E-S states. No network training."""
import base64
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
import sys
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parent
ES = ROOT.parent / "study345es"
sys.path.insert(0, str(ES))
import experiment as S

R = ES / "results"
METHODS = ("probe", "dual", "paired", "pre")
RADIX = np.array([64, 16, 4, 1])
KEY = np.array([4096, 1024, 256, 1])
assert __debug__ and sys.version_info[:2] == (3, 12) and np.__version__ == "2.3.5"


def unpack(path):
    def array(x):
        buf = zlib.decompress(base64.b64decode(x["data"], validate=True))
        return np.frombuffer(buf, dtype=x["dtype"]).reshape(x["shape"])
    return {k: array(v) for k, v in json.loads(path.read_text()).items()}


def old(seed, file):
    with (R / (file + ".csv")).open() as f:
        return [d for d in csv.DictReader(f) if int(d["seed"]) == seed]


def rotate(cases, i, step):
    changed = list(cases)
    if i < 2:
        changed[i+1] = (cases[i+1] + step) % 4
    else:
        panel = S.MAP[cases[3]].copy()
        panel[:, i-2] = (panel[:, i-2] + step) % 4
        changed[3] = panel @ RADIX
    return tuple(changed)


def keys(cases):
    return np.column_stack(cases[:4]) @ KEY


def states(p, x):
    a = x @ p["A"] + p["b"]
    return np.tanh(a), a


def fit(agent, p, fit_cases, train, ty, mask, i):
    # A key deliberately omits the independently resampled, disconnected bank.
    src_keys = keys(fit_cases)
    assert len(np.unique(src_keys)) == len(src_keys) == 6912
    idx = np.full(4**3*256, -1, dtype=int)
    idx[src_keys] = np.arange(len(src_keys))
    visible = mask[:, i] if i >= 2 else np.ones(len(ty), dtype=bool)
    label = fit_cases[i+1] if i < 2 else ty[:, i]
    deltas = [[], []]
    shifts, counts = [], []
    for step in (1, 2, 3):
        donor = rotate(fit_cases, i, step)
        target = idx[keys(donor)]
        keep = (target >= 0) & visible & visible[target]
        c = tuple(a[keep] for a in donor)
        assert np.isin(c[3], agent.seen).all()
        assert np.array_equal(label[target[keep]], (label[keep]+step) % 4)
        donor_x, _ = agent.xy(*c)
        if step == 1:
            counts = np.bincount(label[keep], minlength=4)
            assert counts.min() > 0
        for j, state in enumerate(states(p, donor_x)):
            delta = state - train[j][keep]
            deltas[j].append(delta)
            if step == 1:
                shifts.append(np.stack([delta[label[keep] == k].mean(0) for k in range(4)]))
    axes = []
    for j in range(2):
        d = np.concatenate(deltas[j])
        eig, vec = np.linalg.eigh(d.T @ d)
        assert eig[-3] > 1e-8
        axes.append(vec[:, -3:])
    return axes, shifts, counts, len(d), [a[visible].mean(0) for a in train]


def dual(B, i):
    sl = slice(3*i, 3*i+3)
    assert np.linalg.matrix_rank(B) == 18
    P = B[:, sl] @ np.linalg.pinv(B)[sl]
    expected = np.zeros_like(B)
    expected[:, sl] = B[:, sl]
    assert np.max(np.abs(P @ B - expected)) < 1e-9
    assert np.max(np.abs(P @ P - P)) < 1e-9
    return P


def regressions():
    # Overlapping read directions. The orthogonal edit moves another score.
    B = np.eye(24, 18)
    B[:, 3] = (B[:, 3] + B[:, 0])/np.sqrt(2.)
    d = np.eye(24)[0]
    P = dual(B, 0)
    assert abs(d @ B[:, 3]) > .5 and abs(d @ P @ B[:, 3]) < 1e-12
    assert abs(d @ P @ B[:, 0] - 1) < 1e-12
    assert np.allclose(dual(np.eye(24, 18), 0), np.diag([1]*3+[0]*21))
    z = np.arange(64*256)
    c = tuple(np.unravel_index(z, (4,4,4,256))) + (z,)
    assert np.array_equal(keys(c), z)
    for i in range(6):
        assert np.array_equal(keys(rotate(rotate(c,i,1),i,3)),z)
        assert (keys(rotate(c,i,1)) != z).all()
    print("Overlap, independent coordinates, key identity and inverse rotations passed")


def one(args):
    path, seed = args
    v = unpack(R / f"parameters{seed}.json")
    p = {k[6:]: a for k, a in v.items() if k.startswith("joint_")}
    agent = S.Agent(seed)
    fc, tx, ty, mask = agent.make_fit(seed)
    for key, value in dict(code=agent.code, weights=agent.weights, seen=agent.seen,
                           new=agent.new, hidden=agent.hidden, operative_slot=[agent.swap],
                           fit_external=agent.train_ext, eval_external=agent.ext, fit_mask=mask).items():
        assert np.array_equal(value, v[key]), key
    train = states(p, tx)
    cases = agent.cases("new")
    o, w, m, r, e = cases
    x, y = agent.xy(*cases)
    assert len(y) == 16384 and not np.isin(r, agent.seen).any()
    state = states(p, x)
    z = state[0]
    base = S.predict(p,z)
    prior = old(seed, "decisions")[0]
    metric = old(seed, "metrics")[0]
    assert (base == y).all(1).mean() == float(metric["joint"])
    xe, ye = agent.xy(o,w,m,r,((S.MAP[e]+1)%4) @ RADIX)
    assert np.array_equal(ye,y)
    ext = (S.predict(p, states(p,xe)[0]) == base).all(1).mean()
    assert ext == float(metric["external_stable"])
    ref = {d["role"]: d for d in old(seed, "interventions")}
    B = np.column_stack([v[k+"_space"] for k in S.ROLES])
    rows, info, arrays = [], [], {}
    for i, name in enumerate(S.ROLES):
        axes, shifts, counts, nfit, centers = fit(agent,p,fc,train,ty,mask,i)
        mu = v[name+"_center"]
        assert np.allclose(mu,centers[0],atol=1e-12,rtol=0)
        dec = ((z-mu) @ v[name+"_probe"] + v[name+"_bias"]).argmax(1)
        label = cases[i+1] if i < 2 else y[:,i]
        U, Q = v[name+"_space"], v[name+"_random"]
        Bother = np.delete(B, np.s_[3*i:3*i+3], axis=1)
        D = dual(B,i)
        xd, yd = agent.xy(*rotate(cases,i,1))
        target = states(p,xd)
        direct = S.predict(p,target[0])
        moved = y != yd
        change = moved[:,i]
        assert change.any()
        if i != 1:
            assert change.all()
        allowed = np.zeros_like(moved)
        allowed[:,i] = True
        if i == 0:
            allowed[:,6] = True
        if i >= 2:
            allowed[:,1] = m == i-2
            allowed[:,6] = w == i-2
        assert (allowed | ~moved).all()
        def stable(a):
            return ((a == base) | moved).all(1)
        def donor_acc(a):
            return (a[change,i] == yd[change,i]).mean()
        def original_acc(a):
            return (a[change,i] == y[change,i]).mean()
        def changed(a):
            return ((a == yd) | ~moved).all(1).mean()
        broken = ~stable(direct)
        before = ((base == y) | moved).all(1)
        after = ((direct == yd) | moved).all(1)
        assert not (broken & before & after).any()
        identity = dict(seed=seed,role=name)
        diag = dict(**identity, cases=len(y), changed_primary=int(change.sum()),
                    decode=(dec==label).mean(), input_full=(direct==yd).all(1).mean(),
                    input_changed=changed(direct), input_stable=stable(direct).mean(),
                    external_stable=ext, unstable=int(broken.sum()),
                    broken_from_right=int((broken & before).sum()),
                    fixed_from_wrong=int((broken & after).sum()),
                    both_wrong=int((broken & ~before & ~after).sum()),
                    collisions=int((~change).sum()), pairs=nfit, min_class_pairs=int(min(counts)),
                    condition=np.linalg.cond(B), dual_norm=np.linalg.norm(D,2),
                    other_overlap=np.linalg.norm(U.T @ Bother, "fro")**2/3,
                    probe_paired_overlap=np.linalg.norm(U.T @ axes[0], "fro")**2/3,
                    familiar_donor=np.isin(rotate(cases,i,1)[3],agent.seen).mean())
        assert diag["unstable"] == sum(diag[k] for k in ("broken_from_right","fixed_from_wrong","both_wrong"))
        info.append(diag)
        arrays[name+"_counts"] = counts
        for j, suffix in enumerate(("post","pre")):
            arrays[name+"_"+suffix+"_basis"] = axes[j]
            arrays[name+"_"+suffix+"_translation"] = shifts[j]
            arrays[name+"_"+suffix+"_center"] = centers[j]
        for j in (0,1):
            s, t = state[j], target[j]
            delta = t-s
            norm = np.linalg.norm(delta)
            def pred(a):
                return S.predict(p,np.tanh(a) if j else a)
            def measure(method, move):
                a = pred(s+move)
                agree = (a == direct).all(1)
                keep = stable(a)
                residual = np.linalg.norm(move-delta)/norm
                dz = (np.tanh(s+move) if j else s+move) - z
                return dict(**identity,method=method,full=(a==yd).all(1).mean(),
                            changed=changed(a),stable=keep.mean(),primary=donor_acc(a),
                            donor_agree=agree.mean(),donor_changed_agree=agree[change].mean(),
                            collision_stable=keep[~change].mean() if (~change).any() else None,
                            rel_residual=residual,captured=1-residual**2,
                            move_ratio=np.linalg.norm(move)/norm,
                            other_probe_rms=np.sqrt(np.mean((dz @ Bother)**2)),
                            intact_primary=original_acc(base))
            rand = Q @ Q.T
            sham = pred(s+delta @ rand)
            random_cut = pred(s+(centers[j]-s) @ rand)
            ops = {"pre":axes[1] @ axes[1].T} if j else {
                "probe":U @ U.T,"dual":D,"paired":axes[0] @ axes[0].T}
            for method, P in ops.items():
                assert np.linalg.matrix_rank(P, tol=1e-8) == 3
                rec = measure(method,delta @ P)
                cut = pred(s+(centers[j]-s) @ P)
                rec.update(random_primary=donor_acc(sham),gain=rec["primary"]-donor_acc(sham),
                           cut_primary=original_acc(cut),random_cut_primary=original_acc(random_cut),
                           loss=original_acc(base)-original_acc(cut),
                           specific_loss=original_acc(random_cut)-original_acc(cut),
                           cut_stable=((cut==base)|allowed).all(1).mean())
                if method == "probe":
                    observed = {**diag,**rec}
                    for key, val in ref[name].items():
                        if key == "role":
                            continue
                        k = key.removeprefix("transplant_")
                        if key == "reward_full":
                            actual = (S.reward_predict(v["reward"],xd) == yd).all(1).mean()
                        else:
                            actual = observed[k]
                        assert abs(float(val)-actual) < 1e-12, (seed,name,key,val,actual)
                if method == "dual":
                    assert rec["other_probe_rms"] < 1e-10
                rows.append(rec)
            rows.append(measure("shift_pre" if j else "shift_post",shifts[j][dec]))
    def subset(method):
        return [a for a in rows if a["method"] == method]
    def memory(method):
        return next(a for a in subset(method) if a["role"] == "memory")
    def worst(data,k):
        return min(x[k] for x in data)
    decisions = {}
    common = all(int(prior[k]) for k in list(prior)[1:8])
    inp = (worst(info,"input_full") >= .90 and worst(info,"input_changed") >= .95
           and worst(info,"input_stable") >= .98 and ext >= .99)
    assert inp == int(prior["input_selectivity"])
    for method in METHODS:
        d = subset(method)
        assert len(d) == 6
        gate = [worst(d,"full") >= .90 and worst(d,"changed") >= .95 and
                worst(d,"primary") >= .95 and worst(d,"stable") >= .98,
                worst(d,"gain") >= .40,
                worst(d,"loss") >= .30 and worst(d,"specific_loss") >= .25,
                worst(d,"cut_stable") >= .95]
        if method == "probe":
            assert [int(x) for x in gate] == [int(prior[k]) for k in list(prior)[9:13]]
        for k,a in zip(("transfer","over_sham","necessary","exclusive","four","all12"),
                       gate+[all(gate),common and inp and all(gate)],strict=True):
            decisions[method+"_"+k] = int(a)
    for method in ("dual","paired"):
        a = memory(method)
        decisions[method+"_memory_rescue"] = int(a["primary"]-memory("probe")["primary"] >= .20
                                        and a["primary"] >= .90 and a["stable"] >= .98)
    decisions["memory_alignment"] = int(memory("paired")["captured"]-memory("probe")["captured"] >= .20)
    decisions["coordinate_check"] = int(all(a["donor_agree"] == 1 and a["rel_residual"] < 1e-9
                                              for a in subset("pre")))
    for method in ("shift_post","shift_pre"):
        decisions[method+"_transfer"] = int(worst(subset(method),"donor_agree") >= .95 and
                                               worst(subset(method),"primary") >= .95)
    decisions["input_shortfall"] = int(worst(info,"input_stable") < .98)
    checkpoint = dict(rows=rows,info=info,decisions=dict(seed=seed,**decisions))
    S.pack(path / f"axes{seed}.json", arrays)
    (path / f"seed{seed}.json").write_text(json.dumps(checkpoint,default=lambda x:x.item(),
                                                  separators=(",",":"),allow_nan=False)+"\n")
    return checkpoint

def main(out, jobs):
    out.mkdir(parents=True,exist_ok=False)
    print("Python",sys.version.split()[0],"NumPy",np.__version__)
    regressions()
    records = []
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for seed, result in zip(S.SEEDS,pool.map(one,[(out,s) for s in S.SEEDS]),strict=True):
            assert result["decisions"]["seed"] == seed
            print(seed,"original intervention checks matched")
            records.append(result)
    assert len(records)==16
    operators = {}
    for seed in S.SEEDS:
        for k,a in unpack(out / f"axes{seed}.json").items():
            operators[str(seed)+"_"+k] = a
    S.pack(out/"operators.json",operators)
    assert len(operators) == 16*6*7
    rows = [r for rec in records for r in rec["rows"]]
    info = [r for rec in records for r in rec["info"]]
    assert len(rows) == 16*6*6 and len(info) == 16*6
    S.write_csv(out/"interventions.csv",rows)
    S.write_csv(out/"inputs.csv",info)
    decisions = [rec["decisions"] for rec in records]
    S.write_csv(out/"decisions.csv",decisions)
    checks = []
    for key in list(decisions[0])[1:]:
        count = sum(d[key] for d in decisions)
        assert all(d[key] in (0,1) for d in decisions)
        checks.append(dict(criterion=key,seeds=count,required=12,met=int(count>=12)))
        print(key,count,"of 16")
    assert len(checks) == 31
    S.write_csv(out/"checks.csv",checks)
    summary = []
    for role in S.ROLES:
        for method in METHODS+("shift_post","shift_pre"):
            group = [r for r in rows if r["role"]==role and r["method"]==method]
            assert len(group)==16
            avg = {}
            for k in list(rows[0])[3:]:
                vals = [r[k] for r in group if r.get(k) is not None]
                avg[k] = np.mean(vals) if vals else None
            summary.append(dict(role=role,method=method,**avg))
    S.write_csv(out/"summary.csv",summary)
    with (out/"manifest.sha256").open("w") as f:
        for fp in sorted(out.iterdir()):
            if fp.name != "manifest.sha256":
                print(hashlib.sha256(fp.read_bytes()).hexdigest()," "+fp.name,file=f)
    print("manifest",hashlib.sha256((out/"manifest.sha256").read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    main(Path(sys.argv[1]),int(sys.argv[2]))
