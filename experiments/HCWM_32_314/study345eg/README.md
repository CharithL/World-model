# HCWM 3.45E-G | Reproduction

[Protocol](PLAN.md) · [Status](../CONTINUE.md) · [Workflow](../WORKFLOW.md)

Use Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Linux and GNU coreutils. No earlier weights or external data are used.

```bash
cd experiments/HCWM_32_314/study345eg
work=$(mktemp -d)
bash run.sh "$work/first" --workers 6 2>&1 | tee "$work/first.log"
```

Publish and verify all first outputs before a separate replay.

```bash
bash run.sh "$work/replay" --workers 6 2>&1 | tee "$work/replay.log"
diff -qr "$work/first" "$work/replay"
```

Scores contain nine policies for every seed. Summary and gates record all descriptive and simultaneous decisions. Each weight file contains Q1, Q2, complete table values and counts, and both pooled fallbacks. The manifest covers every CSV. Same-code replay is a numerical reproducibility check rather than independent confirmation.
