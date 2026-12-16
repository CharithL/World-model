# HCWM 3.36 | Restart from the source checkpoint

Check hcwm-23, [CONTINUE.md](../CONTINUE.md) and [the workflow](../WORKFLOW.md). This revision contains the [plan](PLAN.md), runnable sources and [input hashes](protocol.sha256). It contains no new findings.

If the remote branch still ends at the source checkpoint, verify all changed files first. From experiments/HCWM_32_314 in a clean checkout run the following.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study336/protocol.sha256
JOBS=5 bash study336/run.sh study336/results
(cd study336/results && sha256sum -c outputs.sha256)
```

Save failures, partial results and any fixes in order. Publish and verify every result file on the branch before replay or further work. If the results commit is already present, check the manifests and use a second clean worktree there.

```bash
set -eu
sha256sum -c study336/protocol.sha256
(cd study336/results && sha256sum -c outputs.sha256)
JOBS=4 bash study336/run.sh study336/replay
(cd study336/replay && sha256sum -c ../results/outputs.sha256)
diff -r study336/results study336/replay
```

Preserve discrepancies and document the replay, evidence and limitations before advancing.
