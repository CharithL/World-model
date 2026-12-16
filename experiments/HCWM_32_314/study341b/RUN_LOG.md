# HCWM 3.41B | Run record and restart

On hcwm-23 the [source and plan](https://github.com/CharithL/World-model/commit/36cf98e148686634d090b6f6150a569b0dda6589) matched the complete local tree `3be7505a69facdf176a98541c31fa428460a35bf` before execution. All [input hashes](protocol.sha256) passed. The [first outputs](https://github.com/CharithL/World-model/commit/847a9fe3fc22b6dff50df38fc990d46c3ddfff90) were pushed and verified against tree `965618c6ddb3013ca4f3edfab30810ba4f48d451` before replay. All [output hashes](results/outputs.sha256) matched in a separate clean worktree. Recursive comparison included the manifest.

The 11 files matched byte for byte. All ten comparisons passed. The source depends on the unchanged study341/experiment.py. Counts are in results/training.npz. The seven arrays in results/parameters.npz give the conditional packet probabilities, outcome baseline, singular direction, record states, two orders of port choice and common terminal action. The pairs files retain all seed-level cells. Within ideal.csv, suffix 0 is selective and 1 is aliased. The early order earns more even though it misses more omission targets. No original result was overwritten.

## Reproduce from experiments/HCWM_32_314

Use a clean checkout of the results revision or completed study, Linux, Python 3.12.16 and the pinned packages. Check the remote branch and [workflow](../WORKFLOW.md) before any new experiment. Keep all partial attempts. Never overwrite results.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study341b/protocol.sha256
(cd study341b/results && sha256sum -c outputs.sha256)
bash study341b/run.sh study341b/replay
(cd study341b/replay && sha256sum -c ../results/outputs.sha256)
diff -r study341b/results study341b/replay
```
