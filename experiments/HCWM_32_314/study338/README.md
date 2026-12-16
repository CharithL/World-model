# HCWM 3.38 | Restart from the source checkpoint

Check hcwm-23, [CONTINUE.md](../CONTINUE.md) and [the workflow](../WORKFLOW.md). This revision contains the [plan](PLAN.md), runnable sources and [input hashes](protocol.sha256). It contains no new findings.

If the remote branch still ends at the source checkpoint, verify all changed files first. From experiments/HCWM_32_314 in a clean checkout run the following.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study338/protocol.sha256
JOBS=5 bash study338/run.sh study338/results
(cd study338/results && sha256sum -c outputs.sha256)
```

Save failures, partial results and any fixes in order. Publish and verify every result file on the branch before replay or further work. If the results commit is already present, check the manifests and use a second clean worktree there.

```bash
set -eu
sha256sum -c study338/protocol.sha256
(cd study338/results && sha256sum -c outputs.sha256)
JOBS=4 bash study338/run.sh study338/replay
(cd study338/replay && sha256sum -c ../results/outputs.sha256)
diff -r study338/results study338/replay
```

Preserve discrepancies and document the replay, evidence and limitations before advancing.

## Recovery from the failed aggregation

All 40 seed outputs of the [first attempt](https://github.com/CharithL/World-model/commit/8ff749f7460139fb6732f1481d18a06ab6ebd3ae) are archived in [failed01](failed01/README.md). The correction sets `keep_default_na=False` for CSV reads so the literal panel name `null` survives grouping. The matching hash of report.py was updated. The precommitted plan and every simulation parameter and seed are unchanged. After remote verification, run the full corrected procedure into a fresh results directory as above. Compare the five raw files per seed extracted from the corrected ZIPs with the [first raw manifest](failed01/raw.sha256). Use the corrected aggregate tables only.
