# Reproduce E-L

From this directory, use Python 3.12 with NumPy and an absolute new output path. With pipefail enabled run `JOBS=4 bash run.sh "$PWD/results" 2>&1 | tee results.log`. Verify the GitHub archive before using a separate replay directory with JOBS=2. Compare outputs recursively and logs with cmp. All matrices are row-major. The frozen generator reconstructs all data. The E-K findings file is a provenance input. See the [plan](PLAN.md), [status](../CONTINUE.md) and [workflow](../WORKFLOW.md).
