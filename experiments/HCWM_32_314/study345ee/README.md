# HCWM 3.45E-E | Reproduction

[Prospective protocol](PLAN.md) · [Status](../CONTINUE.md) · [Workflow](../WORKFLOW.md)

Use Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Linux and GNU coreutils. No old weights, external data or network access are needed. The shell entry point checks all frozen source hashes, limits numerical libraries to one thread, runs an analytic finite-difference gradient check and dispatches six seed workers.

```bash
cd experiments/HCWM_32_314/study345ee
set -eo pipefail
work=$(mktemp -d)
bash run.sh "$work/first" --workers 6 2>&1 | tee "$work/first.log"
```

Publish and verify the first results before replay.

```bash
bash run.sh "$work/replay" --workers 6 2>&1 | tee "$work/replay.log"
diff -qr "$work/first" "$work/replay"
```

The output directory contains selection.csv, all 36 candidate scores per seed, eight policies per seed, descriptive summaries, all 20 simultaneous decisions and a manifest. The 32 weight files contain the base and four continued neural networks, factor coefficients, direct table values and table counts. Compact channel sequences are zero-based strings. A dash means no channel was admitted. Preserve leading zeros.

Same-machine byte identity is a reproducibility check using the same implementation. A third party should use the frozen source commit, compare its manifest and independently audit the scoring. Preserve partial outputs and logs on any interruption. Do not change a threshold or source before publishing a new checkpoint.
