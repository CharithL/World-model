# HCWM 3.40A | Run record and restart

On hcwm-23 the [source and plan](https://github.com/CharithL/World-model/commit/19151862668e4ed4885ca1051038630b7acfb7d3) matched the complete local tree `f4202a94cb94a870c18e675e46163fd232d191a9` before execution. All [input hashes](protocol.sha256) passed. The [first outputs](https://github.com/CharithL/World-model/commit/d3eb0f664f74ea8d59a3e8561694182e2fce463b) were pushed and verified against tree `44670a674839698d8c0e18034221660d9ede7b94` before replay. All [output hashes](results/outputs.sha256) matched in a separate clean worktree. Recursive comparison included the manifest.

Both calculations ran with three worker processes. All six files matched byte for byte. No seed or fitted weights are involved. All 48 controller evaluations and 12 comparisons, including permanent-outage scores and the negative training decision, are preserved. The 0.161673236-point upper bound triggers the planned skip of 3.40B.

## Reproduce from experiments/HCWM_32_314

Use a clean checkout of the results revision or completed study, Linux, Python 3.12.16 and the pinned packages. Check the remote branch and [workflow](../WORKFLOW.md) before any new experiment. Keep all partial attempts. Never overwrite results.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study340a/protocol.sha256
(cd study340a/results && sha256sum -c outputs.sha256)
bash study340a/run.sh study340a/replay
(cd study340a/replay && sha256sum -c ../results/outputs.sha256)
diff -r study340a/results study340a/replay
```
