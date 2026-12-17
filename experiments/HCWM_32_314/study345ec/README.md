# HCWM 3.45E-C | Reproduction

[Protocol](PLAN.md) · [Status](../CONTINUE.md) · [Workflow](../WORKFLOW.md)

Use the pinned checkout including sibling study345eb. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Linux and GNU coreutils. The script checks both source manifests, sets BLAS to one thread, tests gradients and dispatches six workers. No GPU or external data. The output directory must be fresh and absolute.

```bash
cd experiments/HCWM_32_314/study345ec
set -eo pipefail
work=$(mktemp -d)
bash run.sh "$work/first" 2>&1 | tee "$work/first.log"
```

After publishing and verifying the first results, run separately.

```bash
bash run.sh "$work/replay" 2>&1 | tee "$work/replay.log"
diff -qr "$work/first" "$work/replay"
bash run.sh "$work/first" --reload
```

To reproduce a completed checkout, compare the new first directory to `results` with `diff -qr`. Same-machine replay checks numerical reproducibility. Library and hardware differences may affect floating point results.

The 32 files under weights contain the actor, base monitor and three continued networks, plus the three fitted table heads. Read masks and permutations as strings to preserve leading zeros. The reported choices, route and nine validation risks per seed are in routes.csv. A dash is an empty selection, or W when used as a table source. See candidates.csv for each screen, scores.csv for paired policy outcomes, summary.csv for descriptive statistics and gates.csv for every registered decision. The manifest covers all 37 CSVs. Retain all partial results on interruption. Verify the branch checkpoint before restarting.
