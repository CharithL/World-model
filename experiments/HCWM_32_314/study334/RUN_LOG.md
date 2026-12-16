# HCWM 3.34 | Verification and restart

## Provenance

The initial branch head of hcwm-23 matched the [3.33 checkpoint](https://github.com/CharithL/World-model/commit/4cf0c20b95beb0acb0b1bd0a677d770361c36070) with tree `933840b396f052ee2f9d125bcf688c758de397c6`. The 3.33 input and output manifests passed. The study uses the parent simulator and count-table functions. No pretrained model, external archive or external dataset is required.

1. The [source checkpoint](https://github.com/CharithL/World-model/commit/ca1956735897be8fb0125fd574e9d19f7117854e) was published and verified before experimental execution. The branch head, full tree `6bfe1f0cd086b7f4b85115fae6a53fd15a4a46e7` and all nine changed Git blob identifiers matched. The [plan](PLAN.md) and executable sources remain unchanged.
2. The first execution used five workers. All 12 [protocol entries](protocol.sha256) passed. The two independent likelihood constructions agreed. Checks on probability mass, cue frequency, shuffled information, no-check value and useless-signal value passed. The [exact audit](results/audit.csv) set the [primary threshold](results/threshold.txt) to 0.012599358773852154 token before fitting. The [run transcript](results/run.log) records this order.
3. All 40 independent seed sets completed without execution failures. The [primary passed](results/criteria.csv). Two secondary criteria failed. The full results, including the failures, were saved in the [first outputs](https://github.com/CharithL/World-model/commit/e74ec8e66a4e83efa6572242788840fb98eaa581). The GitHub branch head, full tree `56315d5ce8f3a566297d0226a7f20559eaebad5f` and all 24 changed file identifiers were verified before replay.
4. A separate clean worktree at that tree verified the protocol and the first results before running with four workers. All 23 replay files checked against the [original manifest](results/outputs.sha256) matched. A recursive comparison also matched the manifest itself, giving **24 identical files**. The replay is a reproducibility check on the same observations.

## Reproduce from a clean checkout

Use the first outputs revision or the completed study revision. Run from experiments/HCWM_32_314 on hcwm-23. This run used Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. Floating point, CSV formatting and compression versions may affect byte identity on other systems.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study334/protocol.sha256
(cd study334/results && sha256sum -c outputs.sha256)
JOBS=4 bash study334/run.sh study334/replay
(cd study334/replay && sha256sum -c ../results/outputs.sha256)
diff -r study334/results study334/replay
```

Use JOBS=5 and a different fresh path for original parallelism. The script refuses to overwrite an existing directory. The [source-only restart guide](https://github.com/CharithL/World-model/blob/ca1956735897be8fb0125fd574e9d19f7117854e/experiments/HCWM_32_314/study334/README.md) shows the initial command. After an interruption, check the remote branch, [CONTINUE.md](../CONTINUE.md) and the latest study folder. Preserve all partial outputs and failures. Restart the full run from its seeds after applying the [publication workflow](../WORKFLOW.md).

## Data guide

- [audit.csv](results/audit.csv) gives exact payoffs on the one-token scale across regimes, prices and panels. [likelihoods.npz](results/likelihoods.npz) contains the normalized single-axis probability arrays from [audit.py](audit.py). The two-axis planner enumerates all joint actions under a shared check price. Only the original base condition at price .12 and the useful warning determines the primary threshold.
- The eight archives in [results](results) each cover five seed indices. Each index has a modelNN.npz file and six CSVs for method scores, conditioned agreement, paired cue interventions, fault categories, reversal and training. The initial training, reversal and evaluation histories regenerate from the [fixed seeds](PLAN.md). The archives contain sufficient counts for all models, including every reversal batch.
- To reconstruct the frozen policies, extract a modelNN.npz and read it with numpy.load. For each prefix valid, shuffled, blind, useless or reverse, pass its _payoff and _feedback arrays to tables in [the 3.33 learner](../study333/learner.py). Count arrays store totals then positive outcomes. The direct check policy uses probability on the direct array and the valid motor table. For the dynamic experiment combine the initial and corresponding regime window arrays and sum the appropriate four batches. See [model.py](model.py) and [test.py](test.py).
- [means.csv](results/means.csv) and [panels.csv](results/panels.csv) distinguish total net reward from the fraction of paid probes. The rest column counts the fraction of axes that received a paid rest measurement. This is distinct from the fraction of trials where a joint probe was purchased. [training.csv](results/training.csv) reports pre-update prediction errors.
- [agree.csv](results/agree.csv) describes naturally occurring warnings. [intervention.csv](results/intervention.csv) holds non-cue observations fixed. [faults.csv](results/faults.csv) uses cue −1 for both cue values pooled. Groups are defined in [test.py](test.py). Counts are mean axes per seed. The without_common method reuses the same physical trial, removes the common disturbance and regenerates the cue under the same noise draw. The same labels refer to the original conditioning cases across methods.
- [reversal.csv](results/reversal.csv) reports the separate equal-frequency learning windows. [paired.csv](results/paired.csv), [intervals.csv](results/intervals.csv), [criteria.csv](results/criteria.csv) and [decision.txt](results/decision.txt) record the 40 seed differences, nominal intervals, multiplicity-adjusted tests and decision. Multiply scores by 100 for reward points or percentage points.
