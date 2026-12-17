# Reproduce E-N

Python 3.12 and NumPy. From here enable pipefail and run `bash run.sh "$PWD/results" 2>&1 | tee results.log`. Use a new output path. Publish and verify before repeating with replay and replay.log. Compare all files and both logs. The 24 initial matrices per margin profile are defined by the permutation and integer marginals in the code. All fitted matrices regenerate exactly. The E-M results are checked as provenance. See [protocol](PLAN.md), [status](../CONTINUE.md) and [workflow](../WORKFLOW.md).
