# HCWM 3.36 | Verification, data and restart

## Publication sequence

1. The starting branch [hcwm-23](https://github.com/CharithL/World-model/commit/25f5fb0f369e2e5ea7df416e7fb6ca25f877b673) matched tree `d2b97ad3dbce1e5bc0ac7c26acf16b132ea35568`. The [3.35 record](../study335/RUN_LOG.md) and [workflow](../WORKFLOW.md) specify the prior checkpoint. No external data or learned weights were imported.
2. The [prospective code and plan](https://github.com/CharithL/World-model/commit/3dc66e2374fb795483408176d80f23bb0002a030) were published before execution. The branch head, tree `91b538be4d9e25ff986bf4b4ba93810eb03fcbc4` and ten changed file identifiers matched. All twelve source and input hashes passed.
3. The first run used five workers. The exact [audit](results/audit.csv) set the [primary threshold](results/threshold.txt) to .045555515079490017 before learning. All 40 fits ran to completion on the first attempt. The primary and eight adjusted secondary criteria passed. The separate two-mismatch deduction in the [report](README.md) was made after the run. No test, fit, evaluation or cutoff in the registered comparison changed.
4. The [first outputs](https://github.com/CharithL/World-model/commit/41072577fd617b1bbdd4112060637cba87d7fdfe) matched tree `85139cc913719038704aaaf9baf0ff4517026584`. The immediate first branch check briefly returned a stale head. A fresh read and complete verification confirmed the intended commit and all 18 files before replay. No new push was needed.
5. A separate clean worktree at the verified results tree used four workers. After checking the original input and output manifests, replay regenerated **all 18 files byte for byte**, including 17 files listed by [outputs.sha256](results/outputs.sha256) and that manifest itself. All hash checks and the recursive comparison passed. This tests computational reproducibility with the same seeds.

## Reproduce

From experiments/HCWM_32_314 in a clean checkout of the results or completed revision, using Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. Platform, compression and numerical libraries may affect byte identity.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study336/protocol.sha256
(cd study336/results && sha256sum -c outputs.sha256)
JOBS=4 bash study336/run.sh study336/replay
(cd study336/replay && sha256sum -c ../results/outputs.sha256)
diff -r study336/results study336/replay
```

Use JOBS=5 for original parallelism and always use a fresh output directory. For a source-only recovery follow the [initial guide](https://github.com/CharithL/World-model/blob/3dc66e2374fb795483408176d80f23bb0002a030/experiments/HCWM_32_314/study336/README.md). Check [CONTINUE.md](../CONTINUE.md) and the current branch before resuming. Preserve all failed and partial attempts.

## Reading the saved results

- [Audit](results/audit.csv) gives exact values under the known distributions. [Panels](results/panels.csv) compares the ten methods at each price. [Conditions](results/conditions.csv) splits the primary price by the two rate flags. A one means the second rate in the corresponding panel. Under symmetric rates the flags have no effect. Gross is mean tokens, net subtracts payment, risk is predicted skip error and single is net on the matched single-high pair. Brier and risk are blank for fixed rules with no forecast.
- Each of the eight numbered ZIPs under [results](results) contains five fits with per-seed armsNN.csv and cellsNN.csv and modelNN.npz. The archives were read back before removing the loose files. Each fit stores emissions and mix in log scale, negative log-likelihood traces in loss, the selected initialization, and reward, direct and pooled parameters. To restore a model, extract the NPZ and pass the object returned by numpy.load to [stream](learn.py) along with 24 raw tuples per history encoded by [practice](world.py). Multiply its output by the reward matrix and apply the price rule in [evaluate.py](evaluate.py).
- [Paired differences](results/paired.csv), [intervals](results/intervals.csv), [criteria](results/criteria.csv), [decisions](results/decision.txt) and [run log](results/run.log) preserve the full analysis. The [plan](PLAN.md) lists the streams for reconstructing all draws. Raw event traces are regenerated from those streams.
