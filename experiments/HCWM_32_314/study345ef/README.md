# HCWM 3.45E-F | Reproduction

[Protocol](PLAN.md) · [Status](../CONTINUE.md) · [Workflow](../WORKFLOW.md)

Use Python 3.12 and GNU coreutils. No numerical libraries, prior weights, random sampling or external data are required.

```bash
cd experiments/HCWM_32_314/study345ef
work=$(mktemp -d)
bash run.sh "$work/first" 2>&1 | tee "$work/first.log"
```

Publish and verify the first outputs before running a fresh-directory replay and comparing with `diff -qr`. The four CSV files contain all 128 states, the probe-price frontier, exact summary and ten checks. Fractions are retained as strings alongside decimal values. The manifest covers every CSV.
