# HCWM 3.42 | Run record and restart

On hcwm-23 the [source and plan](https://github.com/CharithL/World-model/commit/f73b860783d782623a5f1699b1b230437af453c2) matched the complete local tree `641b8ee7727e8fe6cbc7325e87ea1f1d9bd2012d` before execution. All [input hashes](protocol.sha256) passed. The [first outputs](https://github.com/CharithL/World-model/commit/bdf34680dd157bb27b190fd63b4d659f8d82db8a) were pushed and verified against tree `5f3407ad534f17845a02959879d96cbef0e802a8` before replay. All [output hashes](results/outputs.sha256) matched in a separate clean worktree. Recursive comparison included the manifest.

All 12 outputs matched byte for byte. All 40 training tables exclude the both-reused combination. The primary and six of seven secondary tests passed. The one-bit superiority test failed. Counts in training.npz are indexed by seed, record, route, action and outcome. In parameters.npz, prob is the conditional packet law, base and axis the 3 × 3 calibration readout, state the code embeddings, port and action the learned decisions, and simple_port, cut and simple_action the binary comparator. Each array begins with fit index. The pairs archives hold all route-specific and fault-specific scores for every seed and method. Cells give averages, seeds.csv the novel-route seed means, and all_routes.csv the wider descriptive population. Net units are tokens. Reproduction uses the locked study341 and study341b dependencies listed in the input manifest.

## Reproduce from experiments/HCWM_32_314

Use a clean checkout of the results revision or completed study, Linux, Python 3.12.16 and the pinned packages. Check the remote branch and [workflow](../WORKFLOW.md) before any new experiment. Keep all partial attempts. Never overwrite results.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study342/protocol.sha256
(cd study342/results && sha256sum -c outputs.sha256)
bash study342/run.sh study342/replay
(cd study342/replay && sha256sum -c ../results/outputs.sha256)
diff -r study342/results study342/replay
```
