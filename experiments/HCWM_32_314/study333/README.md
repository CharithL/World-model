# HCWM 3.33 | Active sensing and memory faults

[Prospective plan](PLAN.md) · [Source hashes](protocol.sha256) · [Workflow](../WORKFLOW.md)

From a clean checkout of hcwm-23 use Python 3.12 and run from experiments/HCWM_32_314. At the source-only checkpoint verify the remote branch head and all published files before executing. Supply only new output directories.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study333/protocol.sha256
JOBS=5 bash study333/run.sh study333/results
(cd study333/results && sha256sum -c outputs.sha256)
```

The audit stops the run if its prerequisites fail. Retain all partial results and any errors. Publish and verify the first results before replaying. At a results checkpoint without a completed run record, restore the same revision in another clean directory and run the following after installing dependencies.

```bash
set -eu
sha256sum -c study333/protocol.sha256
(cd study333/results && sha256sum -c outputs.sha256)
JOBS=4 bash study333/run.sh study333/replay
(cd study333/replay && sha256sum -c ../results/outputs.sha256)
diff -r study333/results study333/replay
```

Keep both outputs if anything differs. Otherwise publish the verification, scientific interpretation and restart record. See the plan for sample sizes, seed derivations, decision thresholds and controls.
