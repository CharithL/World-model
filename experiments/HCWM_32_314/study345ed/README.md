# HCWM 3.45E-D | Reproduction

[Plan](PLAN.md) · [Status](../CONTINUE.md) · [Workflow](../WORKFLOW.md)

Use the complete checkout including the study345eb source and study345ec source, routes and archived weights. The 40 pinned dependencies are listed in dependencies.sha256. Use Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and GNU coreutils on Linux. The script validates all inputs and requires a fresh absolute output path.

```bash
cd experiments/HCWM_32_314/study345ed
set -eo pipefail
work=$(mktemp -d)
bash run.sh "$work/first" 2>&1 | tee "$work/first.log"
```

Publish and verify the results before a separate replay.

```bash
bash run.sh "$work/replay" 2>&1 | tee "$work/replay.log"
diff -qr "$work/first" "$work/replay"
```

A third party can compare to the completed folder with `diff -qr results "$work/first"`. Keep all outcomes. Read codes as four-digit strings, including leading zeros. The symbol at position M gives its code. Channel files cover eight seeds each in ascending order. The field free_eq indicates a separate equality flag. The loss columns with suffix q or quarters use quarter tokens. Policies and prices are exact per-seed sufficient counts for their respective tables. The summary and frontier include rational token values. The circuits and weights remain at the referenced E-C checkpoint. No fitted parameters change here.
