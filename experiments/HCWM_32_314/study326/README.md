# HCWM 3.26 | Remembering action scores helps identify the active controller

[Plan](PLAN.md) · [Identification](results/channels.csv) · [Decision pairs](results/pairs.csv) · [Intervals](results/summary.csv) · [Criteria](results/criteria.csv) · [Weights](results/models.npz) · [Execution](RUN_LOG.md)

**The learner identified the controlling body in 52.53% of trials with the original evidence, 70.84% with the latest pair of recorded action scores and 79.29% with longer records.** Clearing those records after training reduced identification to 49.40%. A fixed eight-step counter still did better at 84.52%. No true controller identity was provided to any fit.

## Which history mattered?

The learner predicts each channel’s utility and learns to combine those predictions from realized payoffs. The new records contain both bodies’ earlier action scores. Their signs indirectly reveal how the inactive body would have behaved. The model can compare these scores against actual past behavior. Shuffling the records over time brought controller identification down to 53.32%. Assigning each body the other body's records reversed most choices, with identification at 20.62%. Keeping the old records but hiding the latest four left 56.05% identification. All of these figures use the full 65,536 evaluation episodes.

## When the bodies favor opposite interventions

| Condition | Majority answer | Parity answer | Majority check | Parity check |
|---|---:|---:|---:|---:|
| No additional record | 51.36% | 52.07% | 50.28% | 50.34% |
| Latest record | 60.36% | 59.28% | 52.68% | 52.70% |
| Long record | 63.45% | 62.82% | 54.21% | 53.77% |
| Four-step gap | 52.67% | 53.45% | 50.43% | 51.05% |
| Records cleared | 50.14% | 51.95% | 49.56% | 50.48% |
| Eight-step counter | 67.55% | 65.94% | 55.79% | 55.37% |
| Known active channel, evaluation only | 75.38% | 72.30% | 58.74% | 57.89% |

Longer records raised answer ordering over the original evidence by 12.09 percentage points [9.42, 14.76] for majority and 10.74 [8.48, 13.01] for parity. Both check scores improved over the fixed-input version, although both remained below the 55% cutoff. After a four-step gap, the advantage over clearing the records remained positive for both answers and majority checking. The parity-check interval included zero. The long fit missed all four comparisons with the counter. Overall 20 of 40 planned bounds passed. Intervals are nominal paired 95% intervals across eight pairs. The supplied history and structured two-channel comparison limit the claim. This shows use of experimentally provided memory and does not establish independent persistence or reflection.

The fixed and long versions differ in feature count. The within-model clearing, permutation and channel-swap tests isolate dependence on the record. They do not establish whether internally learned memory would retain it. No evaluation pair contributed to fitting.
