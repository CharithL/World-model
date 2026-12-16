# HCWM 3.39 | Execution, verification and restart

## Publication sequence on hcwm-23

1. The verified [3.38 checkpoint](https://github.com/CharithL/World-model/commit/565a97df1d35a4bd7b5cb4e11f2388cd910b4383) matched local tree `73530e339df5f55f58cadcd94cfedebac35726d7`. Its input and output manifest checks passed. No older source or checkpoint was modified.
2. The [3.39 sources](https://github.com/CharithL/World-model/commit/e28be333dcc77df76a6ddfecbf7c43e5620f2bec) including the plan were pushed before any execution. The remote branch, full tree `5dbf9e38c46b160ede3d3a042c8f4c6dae75c4ee` and ten changed file identifiers matched. All 25 [input hashes](protocol.sha256) passed. No source fix or new seed was needed.
3. Five workers completed the first run. The exact opportunity for ordinary rerouting without an alternate was .00937227748763747 token and set the margin at .0046861387438187352 before agent evaluation. The primary and eight of ten secondary tests passed. Early reuse of the restored test and the inactive-weight exchange test failed. This misses the full functional criterion.
4. The [first results](https://github.com/CharithL/World-model/commit/b83161d0b0d82d2ebf3416877ec286cdab7cabce) were published and all 26 remote file identifiers and tree `f7c8fc4155bbe4f9553186157eeb660343de81c5` were verified before replay. All ten archives passed integrity checks. They contain 240 seed files in total.
5. A second clean worktree at that results tree used four workers, after verifying the input and first-run output manifests. The replay passed all 25 [original output hashes](results/outputs.sha256). A recursive comparison including the manifest verified all **26 files byte for byte**. This reproduced the computation on the same seeds.

## Reproduction

Use a clean checkout of the outputs revision or the completed study. The verified setup used Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. Numerical and compression libraries can affect byte identity. Run from experiments/HCWM_32_314.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study339/protocol.sha256
(cd study339/results && sha256sum -c outputs.sha256)
JOBS=4 bash study339/run.sh study339/replay
(cd study339/replay && sha256sum -c ../results/outputs.sha256)
diff -r study339/results study339/replay
```

For original parallelism use JOBS=5 and another fresh directory. If interrupted, check the current branch, [CONTINUE.md](../CONTINUE.md) and [workflow](../WORKFLOW.md). A source-only restore should follow the [initial instructions](https://github.com/CharithL/World-model/blob/e28be333dcc77df76a6ddfecbf7c43e5620f2bec/experiments/HCWM_32_314/study339/README.md). Keep partial attempts and failures.

## Data guide

- The [plan](PLAN.md) specifies the experiment, costs, seeds and inference. [design.py](design.py) assembles the crossed conditions by reusing [the 3.38 generator](../study338/design.py) on fresh streams. [agents.py](agents.py) restores the 3.37 mixture and count fits through the unchanged [3.38 policy module](../study338/policy.py). There is no new offline fit. [evaluate.py](evaluate.py) scores decisions and [report.py](report.py) performs the analysis.
- Each of ten ZIPs in [results](results) contains six files per seed for four seeds. scoresNN.csv gives lifetime means, partsNN.csv the phases and their shares, beliefsNN.csv pre-choice state scores, curvesNN.csv event-aligned bins for the no-alternative cells and delaysNN.csv response times for the primary cell. The remaining file stateNN.npz contains the final online states and boundary positions. The saved summaries and model states are accompanied by fixed seed streams for regenerating individual decisions.
- In the NPZ, three has axes for the four adaptive variants in ACTIVE order, 256 lifetimes, A or B, and live, sham or repeat. locked contains the final two scores per lifetime for the 3.38 adaptive, count, direct and no-random variants. Lifetimes are grouped by CELLS order in [design.py](design.py), 64 per condition. The safe-action slot in the reused vectorized 3.38 code is isolated and excluded from all 3.39 measurements. cuts holds the shared boundaries for 64 replicas.
- [Opportunity](results/opportunity.csv) gives known-physics values. [Scores](results/scores.csv) and [phase summaries](results/phases.csv) report net tokens and purchase rates. In these CSVs, live is the fraction of decisions buying a working test and backup is the fraction buying terminal protection. The alternate phase is B's designated period even when B stays inactive. [Identity](results/identity.csv) gives A's pre-decision weights and top-state accuracy. [Trajectory](results/trajectory.csv), [response curves](results/choices.svg), [latencies](results/latency.csv) and [censor flags](results/lag_by_seed.csv) use the windows defined in the plan.
- [Criteria](results/criteria.csv) gives all registered decisions. [Intervals](results/intervals.csv) also includes exploratory contrasts and bootstrap sensitivity. [Paired differences](results/paired.csv), [factorial comparison](results/factorial.csv), [decision summary](results/decision.txt), [threshold](results/threshold.txt) and [log](results/run.log) preserve the full record.
