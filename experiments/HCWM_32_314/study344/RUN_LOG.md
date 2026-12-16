# HCWM 3.44 | Execution and restart

Completed on 16 December 2026 on hcwm-23. [Findings](README.md) · [Mathematical protocol](PLAN.md) · [Fitting protocol](FIT.md) · [Project workflow](../WORKFLOW.md). No computation is queued.

| Published stage | Commit | Git tree |
|---|---|---|
| Exact design and code | [51b94bcd](https://github.com/CharithL/World-model/commit/51b94bcd2c6c23778ca12f4fcfb598a2bc5dfe8f) | `a9acdc85aa0c8e043143c9fd63dd7df3e3f663cb` |
| Exact results | [9eeb76fa](https://github.com/CharithL/World-model/commit/9eeb76fa29dc7c88904eb3a5383644d3f048ec0f) | `3ecaaf8211162219b76dcb2cf81a4f95d2f8db57` |
| Fitting code and decisions | [3cf3ff91](https://github.com/CharithL/World-model/commit/3cf3ff9172407f3cfe66a8da7ac4187872838412) | `338a12ecabf8281e6a1abcb0a4f344e20056510a` |
| Fitted parameters and outcomes | [d4d9a33a](https://github.com/CharithL/World-model/commit/d4d9a33ac38e8f03011429383ab0eda3f428c9dc) | `e55c66828b270b5e6a81fce7faceb6b381b952d8` |

Checked the branch head and compared local Git blob hashes against the corresponding remote files before each run. Verified the exact outputs on the branch and reproduced them in a clean directory before fitting. The exact gate cleared without amendments. The five-worker fit included streams 3440000 through 3440039 and all 40 calibration tables. Published all results and verified their hashes before replay. A separate directory containing 29 verified files regenerated both stages, using three workers for the fits. Recursive comparison included the manifests. All 16 files were identical. No failed executions or amended decision rules.

## Repeat the study

Start from a fresh copy of the completed branch with Python 3.12.16 on Linux. Check the remote revision and use the pinned environment. From experiments/HCWM_32_314 run the following commands with unused output paths.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study344/bound.sha256
(cd study344/bounds && sha256sum -c outputs.sha256)
python -m study344.bound study344/check_bounds
(cd study344/check_bounds && sha256sum -c ../bounds/outputs.sha256)
diff -qr study344/bounds study344/check_bounds
sha256sum -c study344/protocol.sha256
(cd study344/results && sha256sum -c outputs.sha256)
JOBS=3 bash study344/run.sh study344/replay
(cd study344/replay && sha256sum -c ../results/outputs.sha256)
diff -qr study344/results study344/replay
```

## Data map

- [Exact tables](bounds/) store ordered-pair probabilities, task conditions, partitions, the best partition by size, four decision patterns and the gate. A code begins with a literal a to retain leading zeros. Its nine digits index counts 0 to 8. The six digits in a response pattern correspond to the three ascending prices for internal repair, then the same prices for external repair. One means accept.
- [Calibration data](results/training.npz) stores streams, orientations, learned vote weights, counts indexed by fit, disagreements, action and success, and a separate evaluator histogram by fit, fault and count. The learner reads counts only. The exact orientation enumeration is in [physics.csv](results/physics.csv) and aggregate packet frequencies in [frequencies.csv](results/frequencies.csv).
- [Parameters](results/parameters.npz) contains empirical payoff rows, rank-one center, direction, scalar per count, three-message assignments and pooled predictions, fitted four-group predictions, actions and diagnosis for each method. Fault 0 is the internal operation and 1 the external source. Calibration action 0 leaves the system alone, 1 replaces the arithmetic operation, and 2 replaces the source.
- [Expected outcomes](results/cells.npz) has axes fit, method, quantity (net then repair probability), actual fault and offer. The stage and price arrays describe the offers. [Seed means](results/seeds.csv.gz) and [summary](results/summary.csv) report scores in tokens and rates in fractions. Multiply by 100 for points or percentages. Four_patterns checks the decision map for counts 1–4, irrespective of how observations are generated.
- [Criteria](results/criteria.csv) follows the paired one-sided decision rule. A zero p field can encode the strict decision for a constant contrast, or numerical underflow for a nearly constant one. It is not a measured probability of exactly zero. The nominal t interval on a proportion can extend above one. Use the observed 39/40 for the joint response-map result. The tiny advantage over the direct table should be read alongside its two-sided interval.
- The [mathematical manifest](bounds/outputs.sha256) and [fit manifest](results/outputs.sha256) preserve the exact outputs. The service is a simulated alternative implementation. Its matched outcomes are an identifiability control, never an independent sample.
