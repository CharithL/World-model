# HCWM 3.34 | Agreeing memories and a fallible warning

[Prospective plan](PLAN.md) · [Source hashes](protocol.sha256) · [Workflow](../WORKFLOW.md)

At the source checkpoint verify the GitHub branch and every changed file before execution. From a clean checkout of hcwm-23 run from experiments/HCWM_32_314. Use Python 3.12. The script accepts only a fresh output directory.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study334/protocol.sha256
JOBS=5 bash study334/run.sh study334/results
(cd study334/results && sha256sum -c outputs.sha256)
```

The first stage audits both axes and sets the primary margin before any training. Preserve all results including failures. Publish and verify the first result set before a separate replay. If results already exist without a run record, verify that revision and use another clean checkout with dependencies installed.

```bash
set -eu
sha256sum -c study334/protocol.sha256
(cd study334/results && sha256sum -c outputs.sha256)
JOBS=4 bash study334/run.sh study334/replay
(cd study334/replay && sha256sum -c ../results/outputs.sha256)
diff -r study334/results study334/replay
```

Retain both directories if anything differs. Otherwise report the original manifest, the number of matching files and the scientific results. Resume interrupted runs from the documented seeds in a fresh location.
