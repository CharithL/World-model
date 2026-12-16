"""Precommitted lifetime analysis for HCWM 3.45C. No parameter selection."""
from pathlib import Path
import hashlib
import lzma
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import beta, t

CELLS = "A B C D E Cstar T1 T2 T3".split()
METHODS = ["locked", "recheck", "refit", "direct"]
CASES = ["clean", "omission", "intrusion", "misplaced"]
ALPHA = .05 / 35
MIN_LIVES = 64


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def bound(x, upper, binary):
    n = len(x)
    if binary:
        k = int(x.sum())
        lo = lambda a: beta.ppf(a, k, n-k+1) if k else 0.
        hi = lambda a: beta.isf(a, k+1, n-k) if k < n else 1.
        return hi(ALPHA) if upper else lo(ALPHA), lo(.025), hi(.025)
    avg = x.mean()
    err = x.std(ddof=1) / np.sqrt(n)
    w = t.isf(.025, n-1) * err
    return avg + (1 if upper else -1)*t.isf(ALPHA, n-1)*err, avg-w, avg+w


def test(records, group, label, values, threshold, upper=False, binary=False):
    x = np.asarray(values, dtype=float)
    n = len(x)
    require(np.isfinite(x).all(), "nonfinite "+label)
    if binary:
        require(np.isin(x, [0, 1]).all(), "invalid proportion")
    estimate = x.mean() if n else np.nan
    sd = x.std(ddof=1) if n > 1 else np.nan
    lim, lo, hi = bound(x, upper, binary) if n > 1 else (np.nan,)*3
    valid = n >= MIN_LIVES and (binary or sd > 0)
    decision = ("PASS" if (lim < threshold if upper else lim > threshold) else "FAIL") if valid else "INCONCLUSIVE"
    records.append(dict(test=len(records)+1, group=group, endpoint=label, n=n, estimate=estimate,
                        sd=sd, bound=lim, side="upper" if upper else "lower", threshold=threshold,
                        decision=decision, low95=lo, high95=hi, binary=int(binary)))


def verify():
    rows = []
    test(rows, "example", "few", np.ones(20), .5, binary=True)
    test(rows, "example", "zero", np.zeros(128), .10, upper=True, binary=True)
    test(rows, "example", "positive", np.arange(128)+1., 0.)
    test(rows, "example", "negative", -np.arange(128)-1., 0.)
    test(rows, "example", "constant", np.zeros(128), 0.)
    test(rows, "example", "all", np.ones(128), .5, binary=True)
    require([r["decision"] for r in rows] ==
            ["INCONCLUSIVE", "PASS", "PASS", "FAIL", "INCONCLUSIVE", "PASS"], "bound check")
    require(abs(rows[1]["bound"] - (1-ALPHA**(1/128))) < 1e-12, "exact endpoint")
    print("Scoring boundaries PASS")


def save(path, rows):
    tmp = path.with_suffix(".tmp")
    pd.DataFrame(rows).to_csv(tmp, index=False, float_format="%.15g", lineterminator="\n")
    os.replace(tmp, path)


def load(root, panel, c):
    n = 2048 if panel == "natural" and c < 6 else 512
    pieces = []
    expected = []
    for i in range(0, n, 128):
        path = root/"batches"/f"{panel}_{c}_{i}.csv"
        raw = path.read_bytes()
        require(path.with_suffix(".sha256").read_text().split()[0] == hashlib.sha256(raw).hexdigest(), "batch digest")
        x = pd.read_csv(path)
        require(x.cell.eq(c).all(), "cell mismatch")
        if panel == "natural":
            require(np.array_equal(x.life, np.arange(i, i+128)), "life sequence")
        else:
            expected = [(j, f, m) for j in range(i, i+128) for f in CASES for m in METHODS]
            require(list(zip(x.life, x["case"], x.method)) == expected, "probe order")
        require(np.isfinite(x.select_dtypes(include=[np.number]).values).all(), "nonfinite records")
        pieces.append(x)
        # Each file preserves a header and original decimal strings.
        dst = root/"records"/(path.name+".xz")
        packed = lzma.compress(raw, preset=4)
        require(lzma.decompress(packed) == raw, "codec mismatch")
        tmp = dst.with_suffix(".tmp")
        tmp.write_bytes(packed)
        os.replace(tmp, dst)
    return pd.concat(pieces, ignore_index=True)


def check_lives(df):
    birth = df["birth"]
    require(((birth == -1) | birth.between(1,1072)).all(), "invalid birth")
    require((df.locked_adds+df.locked_drops).eq(0).all(), "locked edited")
    expected = np.where(birth < 0, 0, np.minimum(128,1072-birth))
    for method in METHODS:
        d = df.filter(regex="^"+method+"_").rename(columns=lambda s:s[len(method)+1:])
        require((d.npost == expected).all(), "post exposure")
        require(np.allclose(d.gain, d.ordinary_other+d.ordinary_pair+d.altered_other+d.altered_pair,
                            rtol=0., atol=1e-9), "gain decomposition")
        require(((d.hit == -1) | ((d.hit >= 4) & (d.hit <= d.npost))).all(), "duration")
        require(((d.stable == 0) | ((d.hit >= 4) & (d.end_exact == 1))).all(), "retention")
        require(((d.first_edit == -1) | (d.first_edit > birth)).all(), "edit timing")
    require((df.loc[df.initial != df.target, "locked_stable"] == 0).all(), "unsupported success")
    require((df.loc[birth < 0, "recheck_edited"] == 0).all(), "uncommitted edit")
    require((df.loc[df.recheck_edited == 0, "locked_gain"] ==
             df.loc[df.recheck_edited == 0, "recheck_gain"]).all(), "proposal affected behavior before write")


def analysis(root):
    (root/"records").mkdir(exist_ok=True)
    life = {CELLS[c]:load(root, "natural", c) for c in range(9)}
    probes = {CELLS[c]:load(root, "probe", c) for c in range(5,9)}
    tests, summaries, strata, controls, paired, costs = [], [], [], [], [], []
    for cell, d in life.items():
        check_lives(d)
        partial = cell in probes
        entered = d.birth >= 0
        active = entered & (d.altered == 1)
        wrong = active & (d.initial != d.target)
        safe = active & (d.initial == d.target)
        for tag in METHODS:
            x = d.filter(regex="^"+tag+"_").rename(columns=lambda s:s[len(tag)+1:])
            summaries.append(dict(cell=cell, method=tag, n=len(d), net_score=(d.ref+x.gain).mean(),
                reference=d.ref.mean(), gain=x.gain.mean(), gain_vs_locked=(x.gain-d.locked_gain).mean(),
                legacy_early=x.early.mean() if partial else None, promotions=entered.sum(),
                durable=x.durable.mean(), edited=x.edited.mean(), adds=x.adds.mean(), drops=x.drops.mean(),
                proposals=x.proposals.mean(), rejected=x.rejected.mean(), expired=x.expired.mean(),
                ord_other=x.ordinary_other.mean(), ord_pair=x.ordinary_pair.mean(),
                alt_other=x.altered_other.mean(), alt_pair=x.altered_pair.mean()))
            if not partial:
                continue
            for name, sel in [("initially_wrong", wrong), ("initially_right", safe),
                              ("promoted_in_ordinary", entered & ~active), ("never_promoted", ~entered)]:
                q = x.loc[sel]
                strata.append(dict(cell=cell, method=tag, cohort=name, n=len(q),
                    full_horizon=(q.npost == 128).sum(), exposure=q.npost.mean(), active=q.active.mean(),
                    edited=q.edited.mean(), stable=q.stable.mean(), any_hit=(q.hit >= 4).mean(),
                    actions=(q.behavior >= 4).mean(), first_helpful=q.closer.mean(),
                    gain=q.gain.mean(), post_gain=q.postgain.mean(),
                    post_vs_locked=(q.postgain-d.loc[sel, "locked_postgain"]).mean(),
                    median_batches_if_hit=q.loc[q.hit >= 4, "hit"].median() if (q.hit >= 4).any() else None))
        if partial:
            e = d[d.recheck_edited == 1]
            m = e[e.matched == 1]
            paired.append(dict(cell=cell, events=len(e), location_matches=len(m), no_future=(e.fork_n == 0).sum(),
                   mean_future=e.fork_n.mean(), gain_vs_sham=e.fork_sham.mean(),
                   gain_vs_redirect=m.fork_random.mean(), original_size=m.displacement.mean(),
                   redirect_size=m.other_displacement.mean(), first_improved=e.recheck_closer.mean()))
            for tag in ["recheck","refit","direct"]:
                edited=d[tag+"_edited"]==1
                costs.append(dict(cell=cell, method=tag, incorrect_at_promotion=wrong.sum(),
                    already_correct=safe.sum(), corrections_in_all_lives=(wrong & (d[tag+"_stable"]==1)).mean(),
                    eligible_rate=wrong.mean(), edited_given_wrong=edited[wrong].mean(),
                    edited_given_right=edited[safe].mean(), correction_rate=d.loc[wrong,tag+"_stable"].mean()))
        if cell in ["Cstar","T2"]:
            # Eligibility is measured on the common pre-intervention commitment.
            w = d[wrong]
            test(tests, "Natural", cell+" sustained repair given wrong",w.recheck_stable,.20,binary=True)
            test(tests, "Natural", cell+" behavioral success difference",
                 (w.recheck_behavior>=4).astype(int)-(w.locked_behavior>=4).astype(int),0.)
            test(tests, "Natural", cell+" postcommit gain over locked",w.recheck_postgain-w.locked_postgain,0.)
            test(tests, "Natural", cell+" any later edit given right",d.loc[safe,"recheck_edited"],.10,True,True)
    for cell,p in probes.items():
        require((p.loc[p.method=="locked","initial"]==p.loc[p.method=="locked","final_mask"]).all(), "probe lock")
        require((p.loc[(p["case"]!="clean") & (p.method=="locked"),"retained"] == 0).all(), "probe impossibility")
        for case in CASES:
            q=p[p["case"]==case]
            x=q[q.method=="recheck"].set_index("life")
            f=q[q.method=="locked"].set_index("life")
            for tag in METHODS:
                a=q[q.method==tag].set_index("life")
                controls.append(dict(cell=cell, intervention=case, method=tag, n=len(a),
                    retained=a.retained.mean(), behavior=(a.behavior>=4).mean(), edited=a.edited.mean(),
                    closer=a.first_closer.mean(), mean_active=a.active.mean(),gain=a.gain.mean(),
                    gain_vs_locked=(a.gain-f.gain).mean()))
            if cell in ["Cstar","T2"]:
                if case=="clean":
                    test(tests, "Controlled", cell+" unnecessary edit in clean probe", x.edited,.10,True,True)
                else:
                    test(tests, "Controlled", cell+" repair "+case, x.retained, .25 if case=="misplaced" else .50,binary=True)
    for cell in ["Cstar","T2"]:
        x=life[cell]
        e=x[x.recheck_edited==1]
        test(tests,"Causal",cell+" first edit vs no write",e.fork_sham,0.)
        test(tests,"Causal",cell+" first edit vs redirected write",e.loc[e.matched==1,"fork_random"],0.)
    for cell in ["Cstar","T2"]:
        d=life[cell]
        test(tests,"Utility",cell+" gain over fresh refit",d.recheck_gain-d.refit_gain,0.)
    for cell,threshold in [("T2",0.),("Cstar",-.005)]:
        d=life[cell]
        test(tests,"Utility",cell+" gain over locked",d.recheck_gain-d.locked_gain,threshold)
    for cell,bar in [("C",.30460333032924813),("Cstar",.07042958527196891),("T1",0.),("T2",0.),("T3",0.)]:
        test(tests,"Benchmarks",cell+" restricted reference",life[cell].recheck_gain,bar)
    for cell in CELLS[:5]:
        test(tests,"Protection",cell+" durable false creation",life[cell].recheck_durable,.10,True,True)
    test(tests,"Protection","A loss",-life["A"].recheck_gain,.020,True)
    require(len(tests)==35,"wrong endpoint count")
    counts=[]
    for label in dict.fromkeys(t["group"] for t in tests):
        statuses=[t["decision"] for t in tests if t["group"]==label]
        counts.append(dict(group=label,n=len(statuses),passed=statuses.count("PASS"),failed=statuses.count("FAIL"),
                           inconclusive=statuses.count("INCONCLUSIVE"),group_pass=all(x=="PASS" for x in statuses)))
    for name, rows in [("tests",tests),("groups",counts),("natural",summaries),("cohorts",strata),
                       ("probes",controls),("forks",paired),("coverage",costs)]:
        save(root/(name+".csv"),rows)
    print(pd.DataFrame(counts).to_string(index=False))
    print("Full pass:", all(g["group_pass"] for g in counts))


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("expected 'verify' or an output directory")
    if sys.argv[1]=="verify":
        verify()
    else:
        analysis(Path(sys.argv[1]))
