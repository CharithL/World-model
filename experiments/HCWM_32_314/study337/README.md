# HCWM 3.37 | Restart from the source checkpoint

Check hcwm-23, [CONTINUE.md](../CONTINUE.md) and [the workflow](../WORKFLOW.md). This revision contains the [plan](PLAN.md), runnable sources and [input hashes](protocol.sha256). It contains no new findings.

If the remote branch still ends at the source checkpoint, verify all changed files first. From experiments/HCWM_32_314 in a clean checkout run the following.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study337/protocol.sha256
JOBS=5 bash study337/run.sh study337/results
(cd study337/results && sha256sum -c outputs.sha256)
```

Save failures, partial results and any fixes in order. Publish and verify every result file on the branch before replay or further work. If the results commit is already present, check the manifests and use a second clean worktree there.

```bash
set -eu
sha256sum -c study337/protocol.sha256
(cd study337/results && sha256sum -c outputs.sha256)
JOBS=4 bash study337/run.sh study337/replay
(cd study337/replay && sha256sum -c ../results/outputs.sha256)
diff -r study337/results study337/replay
```

Preserve discrepancies and document the replay, evidence and limitations before advancing.
