"""Counterexamples to fixed answers. Run only after publication and verification."""
from fractions import Fraction
from audit import PANEL, ceilings, decisions, enumerate_rows, estimate


def require(ok, message):
    if not ok:
        raise AssertionError(message)
    print("PASS", message)


toy = [dict(x=0, y=0), dict(x=0, y=0), dict(x=0, y=1), dict(x=1, y=1)]
require(estimate(toy, ("x",), "y") == (2, 3, 4, Fraction(3, 4)),
        "cell maxima weighted by multiplicity")
rows = list(enumerate_rows())
balanced, _ = ceilings(rows)
skewed, _ = ceilings(rows + [rows[0]])
require(decisions(skewed) == [False] * 4, "one duplicated case defeats all four fixed ceilings")
for key in ("hidden_world", "hidden_memory", "false_bit_memory", *PANEL):
    altered = dict(balanced)
    altered[key] = Fraction(1)
    check = 3 if key in PANEL else ("hidden_world", "hidden_memory", "false_bit_memory").index(key)
    require(not decisions(altered)[check], f"decision detects change to {key}")
