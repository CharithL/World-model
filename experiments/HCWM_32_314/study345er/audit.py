"""Exact finite-population audit of HCWM 3.45E-R, with the v1 decisions retained."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import csv
import hashlib
import sys

SYMBOLS = range(4)
MAPS = tuple(permutations(SYMBOLS))
READERS = range(len(MAPS))
PANEL = tuple(f"reader_{i}" for i in SYMBOLS)


def response(w, m, r, e):
    # The external reader is present but disconnected by task definition.
    panel = MAPS[r]
    return (w, panel[m], *panel, int(m != w), int(panel[m] != panel[w]))


def factorized(w, m, r):
    inverse = {action: symbol for symbol, action in enumerate(MAPS[r])}
    panel = tuple(next(a for a in inverse if inverse[a] == i) for i in SYMBOLS)
    current = panel[m]
    return (w, current, *panel, int(inverse[current] != w), int(m != w))


def save(path, rows):
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def rotate_map(r):
    return MAPS.index(tuple((x + 1) % 4 for x in MAPS[r]))


def estimate(rows, fields, target):
    """One deterministic prediction per observable cell. Ties get the same score."""
    counts = defaultdict(Counter)
    for row in rows:
        key = tuple(row[k] for k in fields)
        counts[key][row[target]] += 1
    total = sum(c.total() for c in counts.values())
    correct = sum(max(c.values()) for c in counts.values())
    return len(counts), correct, total, Fraction(correct, total)


def ceilings(rows):
    records = []
    rates = {}

    def add(name, fields, target, subset="all", sample=None):
        n, correct, total, value = estimate(rows if sample is None else sample, fields, target)
        rates[name] = value
        records.append(dict(metric=name, observed=" ".join(fields), target=target, subset=subset,
                            groups=n, correct=correct, total=total, exact=str(value), value=float(value)))

    base = ("world", "reader", "external")
    flag = base + ("false",)
    add("hidden_world", ("memory", "reader", "external"), "world")
    add("hidden_memory", base, "current")
    add("false_bit_memory", flag, "current")
    for i in (0, 1):
        sample = [row for row in rows if row["false"] == i]
        if sample:
            add(f"flag_{i}", flag, "current", f"false={i}", sample)
    add("only_bit_no_world_or_reader", ("false",), "current")
    for field in PANEL:
        add(field, ("world", "memory", "external"), field)
    add("joint_panel", ("world", "memory", "external"), "panel")
    return rates, records


def decisions(rates):
    quarter = Fraction(1, 4)
    return [rates["hidden_world"] == quarter, rates["hidden_memory"] == quarter,
            rates["false_bit_memory"] == Fraction(1, 2),
            all(rates[field] == quarter for field in PANEL)]


def enumerate_rows():
    for w, m, r, e in product(SYMBOLS, SYMBOLS, READERS, READERS):
        q = response(w, m, r, e)
        yield dict(world=w, memory=m, reader=r, external=e, current=q[1],
                   panel=" ".join(map(str, q[2:6])), false=q[-2], repair=q[-1],
                   **dict(zip(PANEL, q[2:6])))


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    rows = list(enumerate_rows())
    n = len(rows)
    save(out / "states.csv", [{k: v for k, v in row.items() if k not in PANEL} for row in rows])
    rates, records = ceilings(rows)
    save(out / "ceilings.csv", records)
    triples = list(product(SYMBOLS, SYMBOLS, READERS))
    full = {response(*x, 0) for x in triples}
    short = {(q[0], q[1], q[-2], q[-1]) for q in full}
    preserved = dict(memory=0, world=0, reader=0, external=0)
    changed = dict.fromkeys(preserved, 0)
    rotated = 0
    table = {(w, m, r): response(w, m, r, 0)[1:6] for w, m, r in triples if r < 18}
    never = 0
    held = []
    for row in rows:
        w, m, r, e = (row[k] for k in ("world", "memory", "reader", "external"))
        q = response(w, m, r, e)
        never += m != w
        qm = response(w, (m + 1) % 4, r, e)
        qw = response((w + 1) % 4, m, r, e)
        qr = response(w, m, rotate_map(r), e)
        new_e = rotate_map(e)
        qe = response(w, m, r, new_e)
        rotated += all(a != b for a, b in zip(MAPS[e], MAPS[new_e]))
        preserved["memory"] += qm[0] == q[0] and qm[2:6] == q[2:6]
        changed["memory"] += qm[1] != q[1]
        preserved["world"] += qw[1:6] == q[1:6]
        changed["world"] += qw[0] != q[0]
        preserved["reader"] += qr[0] == q[0] and qr[-2] == q[-2]
        changed["reader"] += all(qr[i] != q[i] for i in range(1, 6))
        preserved["external"] += qe == q
        changed["external"] += qe != q
        if r >= 18:
            current, *panel = table.get((w, m, r), (0,) * 5)
            held.append(dict(false=m != w, current=current == q[1],
                             repair=(current != panel[w]) == bool(q[-1]),
                             panel=sum(a == b for a, b in zip(panel, q[2:6])) / 4))

    def mean(sample, key):
        return sum(row[key] for row in sample) / len(sample)

    held_never = [row for row in held if row["false"]]
    summary = dict(full_classes=len(full), short_classes=len(short), states=n, never_fraction=never/n,
                   hidden_world_ceiling=float(rates["hidden_world"]),
                   hidden_memory_ceiling=float(rates["hidden_memory"]),
                   false_bit_memory_ceiling=float(rates["false_bit_memory"]),
                   hidden_reader_ceiling=float(max(rates[field] for field in PANEL)),
                   flat_current=mean(held, "current"), flat_panel=mean(held, "panel"),
                   flat_repair=mean(held, "repair"), flat_held=len(held),
                   flat_never_cases=len(held_never), flat_never_current=mean(held_never, "current"),
                   flat_never_repair=mean(held_never, "repair"), external_maps_rotated=rotated)
    save(out / "summary.csv", [dict(metric=k, value=v) for k, v in summary.items()])
    save(out / "interventions.csv", [dict(intervention=k, preserved=preserved[k]/n,
                                          targeted_change=changed[k]/n) for k in preserved])
    checks = []

    def check(label, ok):
        checks.append(dict(id=len(checks)+1, criterion=label, decision="PASS" if ok else "FAIL"))
        print(len(checks), checks[-1]["decision"], label)

    check("Full response has 384 classes", len(full) == 384)
    check("Short response has fewer classes", len(short) < 384)
    labels = ("Hidden W ceiling is .25", "Hidden M current ceiling is .25",
              "M replaced by false bit with W R E visible gives .50",
              "Hidden reader ceiling is .25 at every panel coordinate")
    for label, ok in zip(labels, decisions(rates), strict=True):
        check(label, ok)
    check("Held flat reader accuracy is at most .25", summary["flat_panel"] <= .25)
    check("Factorized rule is exact", all(response(*x, 0) == factorized(*x) for x in triples))
    check("Memory intervention is selective", preserved["memory"] == n and changed["memory"] == n)
    check("World intervention is selective", preserved["world"] == n and changed["world"] == n)
    check("Reader intervention is selective", preserved["reader"] == n and changed["reader"] == n)
    check("External intervention has no effect", rotated == n and preserved["external"] == n)
    check("Never-true fraction is three quarters", never * 4 == 3 * n)
    check("Held flat current and repair are at most .25",
          summary["flat_never_current"] <= .25 and summary["flat_never_repair"] <= .25)
    save(out / "checks.csv", checks)
    original = list(checks)
    original[4] = dict(id=5, criterion="M replaced by false bit with W R E visible gives .25",
                       decision="PASS" if rates["false_bit_memory"] == Fraction(1, 4) else "FAIL")
    save(out / "original_criteria.csv", original)
    print("Original check 5", original[4]["decision"], "observed", rates["false_bit_memory"])
    with (out / "manifest.sha256").open("w") as f:
        for path in sorted(out.glob("*.csv")):
            print(hashlib.sha256(path.read_bytes()).hexdigest(), " " + path.name, file=f)
    print("classes", len(full), len(short), "states", n)
    print("manifest", hashlib.sha256((out / "manifest.sha256").read_bytes()).hexdigest())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
