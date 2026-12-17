# E-O reproduction

Use Python 3.12 and NumPy. From this directory with pipefail enabled run `JOBS=4 bash run.sh "$PWD/results" 2>&1 | tee results.log` into a fresh path. Verify the GitHub archive before the replay. Repeat with JOBS=2 and replay and replay.log as new paths. Compare directories recursively and both logs byte for byte. Weights, held split order and sufficient counts use row-major storage. All training cases regenerate from the seeds. The E-N results file is a provenance check. See [design](PLAN.md), [status](../CONTINUE.md) and [workflow](../WORKFLOW.md).
