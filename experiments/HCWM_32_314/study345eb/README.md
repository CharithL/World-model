# HCWM 3.45E-B | Reproduction

[Prospective design and gates](PLAN.md) · [Study status](../CONTINUE.md) · [Workflow](../WORKFLOW.md)

Use the source commit identified in the later run log, or the verified source-only branch tip when starting the first execution. Start at the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. Use Linux with GNU coreutils. No GPU, downloads or older model files are needed. The shell entry point verifies frozen file hashes, limits BLAS to one thread, runs a gradient check and dispatches six seed workers. Avoid Python optimization flags. Use new absolute output directories. Preserve the first run and publish it before replay.

```bash
cd experiments/HCWM_32_314/study345eb
set -eo pipefail
work=$(mktemp -d)
bash run.sh "$work/first" --workers 6 2>&1 | tee "$work/first.log"
```

Once the first output checkpoint is published and verified, use the following commands in the same shell.

```bash
bash run.sh "$work/replay" --workers 6 2>&1 | tee "$work/replay.log"
diff -qr "$work/first" "$work/replay"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B verify.py "$work/first"
```

For third-party reproduction from a completed checkout, compare the new directory with `results` using `diff -qr`. Floating-point changes across processors, math libraries and NumPy builds can affect bytes. Report discrepancies. Inspect results using the original gates.

* `seeds.csv` has the channel permutation (first two entries give U and V), reader permutation, selections and actor accuracy. Channel labels are zero-based digits. Read compact digit sequences as strings to preserve leading zeroes. A dash indicates the empty channel set or W as the table source.
* `selection.csv` and `candidates.csv` have the active and control screens. The latter stores every cross-fit score. `scores.csv` records all nine policies on paired panels. `summary.csv` gives descriptive statistics and `gates.csv` gives all simultaneous intervals and decisions.
* `weights/seedNN.csv` contains six neural checkpoints per seed including the actor, plus the selected reward table for each cue. Arrays are row-major in the recorded shape. See `verify.py` for loading, mask recovery and scoring without training. `manifest.sha256` covers all output CSV files. No fitting state is carried to another study.

If interrupted, preserve partial output and the error log. Follow the branch workflow before retrying. No automatic next experiment.
