# HCWM 3.45E-I | Delayed feedback creates a viable belief task

**All twelve registered feasibility checks passed.** The selected cell uses hazard 1/8, probe cost 1/4 and a 64-trial horizon. The exact active controller probes on 35.89% of trials. This qualifies a later neural E-J comparison. Level 8 remains unresolved.

[Protocol](PLAN.md) · [All decisions](results/checks.csv) · [Selected cell](results/selection.csv) · [Full grid](results/grid.csv) · [Replay](RUN_LOG.md)

## Selected comparison

| Controller | Reward per step | Active advantage |
|---|---:|---:|
| Exact active belief | 0.473087 | — |
| Best fixed interval, every 3 trials | 0.454468 | 0.018619 |
| Memoryless optional probe | 0.437500 | 0.035587 |
| Probe every trial | 0.375000 | 0.098087 |
| Never probe | 0.367188 | 0.105899 |

The active controller's 35.89% probe rate lies between the fixed-interval rate of 34.38% and memoryless rate of 28.13%. Its gain therefore comes from state-dependent probe timing and graded source belief, rather than a larger probe budget alone.

## Interpretation

Withholding repair feedback removes E-H's shortcut in which an ordinary action outcome often reveals the source. Under the frozen E-I task, retaining and updating source belief has material decision value and adaptive probe timing beats a strong last-probe-plus-age schedule.

This is a mathematical feasibility result. The exact belief state is one scalar and remains a sufficient compact strategy. Candidate sources, causal probe, hazard, action meanings and feedback boundary are supplied. The same algorithm can monitor an external service. Consequently, E-I establishes a useful training target, not Level 8 or a learned self-model.

## E-J requirement

Any neural E-J must use fresh seeds and frozen thresholds. It should compare recurrent learning with the exact Bayesian controller, last-probe-plus-age, a fitted finite-history table, reward-only recurrence and an observationally matched external-service condition. Transfer must include unseen hazards, probe prices and source-label permutations. Causal state transplantation and probe-signal inversion should test behavioral dependence, while the external-service match prevents interpreting generic change-point tracking as self-modelling.
