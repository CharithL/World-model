# HCWM 3.35 | Context and agreement without a reliability warning

[Prospective plan](PLAN.md) · [Source and input hashes](protocol.sha256) · [Publication workflow](../WORKFLOW.md)

At the source checkpoint, verify the published GitHub head and changed files before running any code. Use Python 3.12 in a clean checkout of hcwm-23. Run from experiments/HCWM_32_314. No archives or pretraining required.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study335/protocol.sha256
JOBS=5 bash study335/run.sh study335/results
(cd study335/results && sha256sum -c outputs.sha256)
```

Publish all outputs, including failures, and verify that revision before any replay. At the outputs checkpoint use a separate clean checkout with the same dependencies.

```bash
set -eu
sha256sum -c study335/protocol.sha256
(cd study335/results && sha256sum -c outputs.sha256)
JOBS=4 bash study335/run.sh study335/replay
(cd study335/replay && sha256sum -c ../results/outputs.sha256)
diff -r study335/results study335/replay
```

Always use a new destination. Preserve both sets of results if they differ. Publish the run record and interpretation afterward.
