# HCWM 3.33 | Execution record and restart

On 15 December 2026 the starting GitHub branch hcwm-23 matched the [3.32 checkpoint](https://github.com/CharithL/World-model/commit/14305ff46244dacadae05674ca797d17a6dd1046) at tree `6f09e79c7a108ba9cf939156bd010fce0be388b0`. The previous protocol and results checks passed. The new study uses no archived weights.

## Publication sequence

1. The [prospective source revision](https://github.com/CharithL/World-model/commit/38df75a47af2f7c20837ed1cb336b704013db01f) was published before compiling, testing or executing the study. The branch head, full Git tree `bbb1578fc7a6dff6ab3ad7fa5dd4c566093375c7` and all ten changed file identifiers matched. The plan and all executable files remain unchanged. The [manifest](protocol.sha256) verified all eight entries.
2. The first execution used five workers. The finite audit passed before training. All 40 independently seeded actors and 40 passive observers finished. Checks on probability normalization, matching, action counts, passive copies and unaltered records passed. There were no execution failures. The [primary comparison](results/criteria.csv) missed the prospective threshold. The remaining five comparisons are descriptive under the stopping rule. See [interpretation](README.md).
3. The [first results](https://github.com/CharithL/World-model/commit/38874ebe76498464fe3800b43690aaad406d8013) were published before replay. The branch head, full Git tree `7b152c4ca31bbc676f11468a686fa8ea098514aa` and all 19 changed file identifiers were verified.
4. A separate clean worktree at that exact tree verified the plan and first output hashes, then ran with four workers. All 18 files in [outputs.sha256](results/outputs.sha256) passed the original SHA-256 checks. A recursive byte comparison also matched the manifest, giving **19 identical files**. The replay verifies reproducibility on the original observations.

## Reproduce from a clean checkout

Use the first results revision or the completed 3.33 checkpoint. Run from experiments/HCWM_32_314. No archive extraction is needed. The tested environment used Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0 on Linux. Numerical libraries, platform and compression versions can affect exact byte matches.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study333/protocol.sha256
(cd study333/results && sha256sum -c outputs.sha256)
JOBS=4 bash study333/run.sh study333/replay
(cd study333/replay && sha256sum -c ../results/outputs.sha256)
diff -r study333/results study333/replay
```

For the original parallelism use JOBS=5 and an unused output directory. The runner refuses to overwrite previous results. The [original restart instructions](https://github.com/CharithL/World-model/blob/38df75a47af2f7c20837ed1cb336b704013db01f/experiments/HCWM_32_314/study333/README.md) show how to run from source only. To restart after interruption, check the remote branch, [CONTINUE.md](../CONTINUE.md) and latest study directory. Retain partial outputs and failures. Follow the [workflow](../WORKFLOW.md) before any revised execution.

## Data and model guide

- [feasibility.csv](results/feasibility.csv) gives exact expected net payoffs under the distribution of test blocks. [separation.csv](results/separation.csv) records every pairwise total variation distance under all five options. [reference.npz](results/reference.npz) stores the generative likelihood, joint history probabilities, gross values and posterior payoff table used only by the ideal observer.
- [training.csv](results/training.csv) records batch statistics before each update. The four archives [00–09](results/seeds00-09.zip), [10–19](results/seeds10-19.zip), [20–29](results/seeds20-29.zip) and [30–39](results/seeds30-39.zip) each contain ten model files, ten full arm tables and ten matched memory tables. Each model includes all sufficient counts for the active, direct and separate passive policies and both learning histories. Per-trial random draws regenerate from [the published seeds](PLAN.md).
- Extract a modelNN.npz file and load it with numpy.load. In [learner.py](learner.py), call tables with the payoff and feedback arrays, or passive_payoff and passive_feedback. The returns are the terminal token estimates, predicted optional reading probabilities and gross action values. Pass the direct array to probability for the direct policy. Counts store total observations first and positive outcomes second. The learned policies use no fitted parameters beyond these tables.
- [means.csv](results/means.csv), [costs.csv](results/costs.csv), [panels.csv](results/panels.csv) and [individual.csv](results/individual.csv) aggregate by method, cost, condition and individual. All raw scores use a one-token scale. The report multiplies by 100 for readability. The column correct is the physical direction success fraction before reward noise. Net subtracts the check fee from the realized token average. Rest and move are fractions of axes. The [memory summary](results/memory.csv) averages within-condition contrasts. Its count column is the mean number of axes per matched cell, not a sample of independent learners.
- [paired.csv](results/paired.csv) preserves the 40 seed-level differences. [intervals.csv](results/intervals.csv) gives nominal paired t intervals and percentile bootstrap intervals. [criteria.csv](results/criteria.csv) distinguishes a threshold crossing from a confirmatory pass under hierarchical testing. [decision.txt](results/decision.txt) and [run.log](results/run.log) preserve the decision and execution stages.
