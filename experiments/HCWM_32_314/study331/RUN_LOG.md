# HCWM 3.31 execution record

## Provenance

On 15 December 2026 the starting [3.30 checkpoint](https://github.com/CharithL/World-model/commit/5dcc543de5fb345d5403eda496253ee6670cf618) matched the GitHub archive revision. After restoring the archives, all six protocol and results manifests from 3.25 through 3.30 passed. A fresh three-worker 3.30 run reproduced all four tables and their manifest byte for byte.

The [3.31 source checkpoint](https://github.com/CharithL/World-model/commit/6e311aae8893f471707ec951467c5fa51e895896) was published on hcwm-23 before compilation, testing or execution. The Git tree matched the local tree and all 12 changed blob identifiers were checked against the published commit. All 54 entries in [protocol.sha256](protocol.sha256) passed. The source-checkpoint README was the pre-run restart guide. The plan and executable files remain unchanged.

The first execution used JOBS=4 and EVAL_JOBS=2. The prediction timing check passed and the largest discrepancy in the [five gradient checks](results/audit.csv) was 4.01e−12. All four fits completed 20 epochs. The matched-history invariants and the checks of current scores against realized actions passed. The study completed without an execution error. Four of the 20 scientific thresholds failed and remain in [criteria.csv](results/criteria.csv).

The [first outputs](https://github.com/CharithL/World-model/commit/2b70285a72d12240106b57214fa3879b951d650b) were published before replay. The remote head, complete tree and 17 changed blob identifiers were verified against the local results. The replay used a separate clean working tree at those contents, a fresh extraction of the archives, JOBS=3 and EVAL_JOBS=1.

**Replay result**  All 16 files in the original manifest passed SHA-256 verification. A recursive byte comparison of both output directories also matched the manifest itself, for 17 identical files. The replay is a reproducibility check on the same observations.

## How to reproduce

Use a clean checkout of hcwm-23 and run the following from experiments/HCWM_32_314. The tested environment used Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and g++ 14.2.0 on Linux. The simulator uses native CPU optimization. Other processors or numerical libraries may change floating-point results.

```bash
set -eu
python -m pip install -r requirements.txt
python unpack.py
sha256sum -c study331/protocol.sha256
(cd study331/results && sha256sum -c outputs.sha256)
JOBS=3 EVAL_JOBS=1 bash study331/run.sh study331/replay
(cd study331/replay && sha256sum -c ../results/outputs.sha256)
diff -r study331/results study331/replay
```

For the original parallelism use JOBS=4 and EVAL_JOBS=2 with another fresh output directory. Never reuse the results directory. Keep discrepancies for diagnosis. The [manifest](results/outputs.sha256) covers four parameter files, four loss traces, the audit, six data and summary tables and the run log.

## Restoring a fitted learner

In [learner.py](learner.py), Tracker.load reads tracker0.npz through tracker3.npz from [results](results). Use the same fit index in study330.study.load()[rep][1] for the frozen response decoder from study329/results/models.zip. The value model comes from study328.study.base() using study326/results/models.npz. See [evaluate.py](evaluate.py) for the exact order, state initialization, counterfactual inputs and query. The saved weights suffice for evaluation. Optimizer state was not checkpointed for mid-epoch resumption. All full fits restart from their recorded seeds.

The [report](README.md) distinguishes identification, choice transfer, evidence from earlier observations and the limits of the self-model claim. The next proposed study is in [CONTINUE.md](../CONTINUE.md).
