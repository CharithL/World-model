# HCWM 3.39 | Restart from the source checkpoint

Check hcwm-23, [CONTINUE.md](../CONTINUE.md), the [workflow](../WORKFLOW.md) and [prospective plan](PLAN.md). This revision contains no 3.39 results. Verify the remote source files before any execution. In a clean checkout run these commands from experiments/HCWM_32_314.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study339/protocol.sha256
JOBS=5 bash study339/run.sh study339/results
(cd study339/results && sha256sum -c outputs.sha256)
```

Preserve all partial results and failures. Verify a published correction before a retry in a new directory. Publish and verify all completed outputs before replay or further work. If results already exist, start from a clean second worktree at the verified outputs revision and use the commands below.

```bash
set -eu
sha256sum -c study339/protocol.sha256
(cd study339/results && sha256sum -c outputs.sha256)
JOBS=4 bash study339/run.sh study339/replay
(cd study339/replay && sha256sum -c ../results/outputs.sha256)
diff -r study339/results study339/replay
```

Record all discrepancies, the replay and interpretation before advancing.
