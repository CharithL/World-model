"""Combine runs/*.csv into lifetimes.csv, passive.csv and intervals.csv (seed-level bootstrap)."""
import glob, io, sys
import numpy as np
import pandas as pd

src = sys.argv[1] if len(sys.argv) > 1 else "runs"
tag = sys.argv[2] if len(sys.argv) > 2 else ""
life, passive = [], []
for f in sorted(glob.glob(f"{src}/*.csv")):
    a, b = open(f).read().split("#passive\n")
    life.append(pd.read_csv(io.StringIO(a)))
    passive.append(pd.read_csv(io.StringIO(b)))
life = pd.concat(life).sort_values(["seed", "arm", "member", "test"])
passive = pd.concat(passive).sort_values(["seed", "arm", "member", "gap", "wipe"])
life.to_csv(f"lifetimes{tag}.csv", index=False)
passive.to_csv(f"passive{tag}.csv", index=False)

rng = np.random.default_rng(22)
B = 20000


def ci(x):
    x = np.asarray(x, float)
    idx = rng.integers(0, len(x), (B, len(x)))
    m = x[idx].mean(1)
    return x.mean(), *np.percentile(m, [2.5, 97.5]), int((x > 0).sum())


def seedmean(df, **k):
    q = df
    for c, v in k.items():
        q = q[q[c] == v]
    return q.groupby("seed").mean(numeric_only=True)


rows = []
ARMS = {0: "full", 1: "signature", 2: "bandit"}
BL = {0: "oracle", 1: "ideal observer", 2: "stay/switch", 3: "cycle", 4: "always accept", 5: "always resample", 6: "always rehearse", 7: "delay-blind ideal"}
TEST = {0: "normal", 1: "fault x.75", 2: "traces off", 3: "recurrence wiped"}
for arm, an in ARMS.items():
    for t, tn in TEST.items():
        s = seedmean(life, arm=arm, test=t)
        for col in ["life", "healthy_remedy", "match"]:
            rows.append((f"{an} {tn} {col}", *ci(s[col])))
for bl, bn in BL.items():
    for t in (0, 1):
        s = seedmean(life, arm=-1, member=bl, test=t)
        for col in ["life", "healthy_remedy", "match"]:
            rows.append((f"{bn} {TEST[t]} {col}", *ci(s[col])))

L = lambda arm, t=0, m=None: (seedmean(life, arm=arm, test=t) if m is None else seedmean(life, arm=arm, member=m, test=t))["life"]
rows += [
    ("life full - always accept", *ci(L(0) - L(-1, 0, 4))),
    ("life full - stay/switch", *ci(L(0) - L(-1, 0, 2))),
    ("life full - ideal observer", *ci(L(0) - L(-1, 0, 1))),
    ("life ideal - delay-blind ideal", *ci(L(-1, 0, 1) - L(-1, 0, 7))),
    ("life signature - full", *ci(L(1) - L(0))),
    ("life full - bandit", *ci(L(0) - L(2))),
    ("life full traces off - normal", *ci(L(0, 2) - L(0))),
    ("life full wiped - normal", *ci(L(0, 3) - L(0))),
]
for gap in (0, 3):
    for arm, an in ARMS.items():
        for wipe in (0, 1):
            s = seedmean(passive, arm=arm, gap=gap, wipe=wipe)
            for col in ["net", "match", "opposite", "accept"]:
                rows.append((f"passive gap{gap} {an}{' wiped' if wipe else ''} {col}", *ci(s[col])))
        p0 = seedmean(passive, arm=arm, gap=gap, wipe=0)["net"]
        p1 = seedmean(passive, arm=arm, gap=gap, wipe=1)["net"]
        rows.append((f"passive gap{gap} {an} wiped - intact", *ci(p1 - p0)))
    for bl in (1, 7, 2, 3):
        s = seedmean(passive, arm=-1, member=bl, gap=gap)
        rows.append((f"passive gap{gap} {BL[bl]} net", *ci(s["net"])))
    a0 = seedmean(passive, arm=0, gap=gap, wipe=0)["net"]
    a1 = seedmean(passive, arm=1, gap=gap, wipe=0)["net"]
    a2 = seedmean(passive, arm=2, gap=gap, wipe=0)["net"]
    rows.append((f"passive gap{gap} signature - full", *ci(a1 - a0)))
    rows.append((f"passive gap{gap} full - bandit", *ci(a0 - a2)))

out = pd.DataFrame(rows, columns=["contrast", "mean", "lo95", "hi95", "positive_seeds"])
out.to_csv(f"intervals{tag}.csv", index=False)
pd.set_option("display.width", 200, "display.max_rows", 500)
print(out.round(4).to_string(index=False))
