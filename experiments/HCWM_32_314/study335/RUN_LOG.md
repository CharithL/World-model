# HCWM 3.35 | Verification and restart

## Publication sequence

The starting [3.34 checkpoint](https://github.com/CharithL/World-model/commit/2767da22d7a2237eb0c8a4977abd232045859b2a) on hcwm-23 matched tree `1db620b2cbcb622c0ec2ede29d2c45edd13063b8`. The parent protocol and results passed verification. No prior learned weights or external data were used.

1. The [3.35 source](https://github.com/CharithL/World-model/commit/94de5337024020fa23fa4a1002bfc29603ec1f21) was published before execution. The remote branch head, full tree `4ec1416bfe996c609d7ebb924fa209042a670784` and ten changed blob identifiers matched. All 16 [input and protocol hashes](protocol.sha256) passed. The executable sources and plan remain unchanged.
2. The first execution used five workers. The exact [audit](results/audit.csv) set the [primary threshold](results/threshold.txt) to 0.0182248908292037 tokens before learning. All 40 seed sets completed for both panels, with no execution failures. The primary and seven of nine secondary criteria passed. Both comparisons with the direct policy failed. The directional harm test measures a genuine downside of the learned expectation.
3. The [first results](https://github.com/CharithL/World-model/commit/ea865c9cea5579d78656c5e33540230e92a50c8f) were verified on the branch before replay. The complete tree `7be8ae9f873fa963a5d326a2b3acfe7f3a801eca` and all 22 changed file identifiers matched the local outputs.
4. A separate clean worktree at that tree used four workers after verifying the source protocol and the first results. All 21 hashed files passed checks against the [original manifest](results/outputs.sha256). A recursive comparison including that manifest matched all **22 files**. This is a reproducibility check on the original data.

## Restore and replay

Use a clean checkout of the first outputs revision or the completed checkpoint. Run from experiments/HCWM_32_314. The tested environment used Linux with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. Numerical and compression libraries can affect byte identity.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study335/protocol.sha256
(cd study335/results && sha256sum -c outputs.sha256)
JOBS=4 bash study335/run.sh study335/replay
(cd study335/replay && sha256sum -c ../results/outputs.sha256)
diff -r study335/results study335/replay
```

For original parallelism use JOBS=5 and another fresh directory. The [source restart guide](https://github.com/CharithL/World-model/blob/94de5337024020fa23fa4a1002bfc29603ec1f21/experiments/HCWM_32_314/study335/README.md) covers the source-only checkpoint. After interruption check the branch head, [CONTINUE.md](../CONTINUE.md) and latest study folder. Preserve partial outputs and failures. Restart from fixed seeds after satisfying the [workflow](../WORKFLOW.md).

## Data and model guide

- [feature_laws.npz](results/feature_laws.npz) stores the exact joint masses of the context or count and current sensor sign. [audit.csv](results/audit.csv) reports expected values and optimal check rates by input, environment and cost. The initial [plan](PLAN.md) defines the seed streams and estimands.
- The eight seeds archives in [results](results) contain five complete seed sets each. For each index there are model counts and five CSVs for method scores, matched interventions, agreement subsets, learning traces and fitted conditional predictions. Each seed includes two separate fits and environments. Random draws regenerate from the seeds. The results files do not contain raw trial traces.
- Extract modelNN.npz and load with numpy.load. For either label or history and a method such as full, pass the corresponding payoff and feedback counts (e.g. history_full_payoff and history_full_feedback) to tables in [the 3.33 learner](../study333/learner.py). Use probability on the direct counts to restore the direct check policy, which shares the full terminal table. See [learn.py](learn.py).
- [panels.csv](results/panels.csv) covers all prices and transfer variants. In the symmetric panel, neutral and neutral_shuffled were fitted on symmetric data. The full and shuffled rows use the frozen original learners. [errors.csv](results/errors.csv) reports actual outcomes and forecast quality by observed agreement type. For the history panel, typical means in the majority of the preceding seven first readings. [interventions.csv](results/interventions.csv) holds the actual current sensory evidence fixed.
- [paired.csv](results/paired.csv) preserves per-seed differences. [intervals.csv](results/intervals.csv) reports nominal t and bootstrap intervals. [criteria.csv](results/criteria.csv) preserves adjusted decisions, with [decision.txt](results/decision.txt) and [run.log](results/run.log) summarizing the run. Scores use a one-token scale. Multiply by 100 for reward points or percentage points.
