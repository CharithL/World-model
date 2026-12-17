# Frozen E-T diagnostic

Read [PLAN.md](PLAN.md), [E-S](../study345es/RESULTS.md), [workflow](../WORKFLOW.md) and [continuation](../CONTINUE.md). Use Linux with Python 3.12 and NumPy 2.3.5. The only fit is an analyst's deterministic summary of training contrasts. No network updates or downloads. All 16 original parameter files and dependencies are required.

Verify the published head and source files before execution. From this directory, in a fresh work area, run

```bash
set -euo pipefail
work=$(mktemp -d)
JOBS=4 bash run.sh "$work/first" 2>&1 | tee "$work/first.log"
```

Publish all first outputs as results/ and results.log and verify them on GitHub before replay. If a run fails preserve all partial files and logs before any retry. On interruption check the current branch before resuming and never duplicate a live job. If first results are already published, verify them and use those as first. Replay separately.

```bash
JOBS=2 bash run.sh "$work/second" 2>&1 | tee "$work/second.log"
diff -qr "$work/first" "$work/second"
cmp "$work/first.log" "$work/second.log"
(cd "$work/second" && sha256sum -c "$work/first/manifest.sha256")
```

Record the comparison, next step and failures. Preserve both copies on any mismatch. No new independent evidence from replay. The input manifest binds the original E-S result manifest, checked separately by run.sh. Diagnostic arrays in operators.json use the same zlib/base64 C-order format as E-S. All projectors can be recovered from saved axes and the E-S probes. Per-seed JSON checkpoints contain row metrics and operators. Aggregated tables report all seeds, interventions, comparisons and criteria.
