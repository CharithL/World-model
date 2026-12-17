# HCWM 3.45E-J | Learned tracking survives, a short table competes

The 16 primary recurrent networks learned to estimate the active source under delayed feedback. All 11 registered functional checks passed, with the four-step comparison at exactly 12/16. Nineteen of 23 checks passed overall. Four failed (15, 16, 21, 22). The result supports learned tracking in a supplied planner. It does not identify a model of the learner's own fallible representation.

[All decisions](results/gates.csv) · [Passive results](results/summary.csv) · [Active results](results/active.csv) · [Per-hazard detail](results/detail.csv) · [Protocol](PLAN.md) · [Verification](RUN_LOG.md)

## What the networks learned

Mean belief absolute error was 0.02229 on the selected hazard and 0.02856 across the two held hazards. Passive repair regret was 0.000831 and 0.001346 tokens per step respectively. On the selected hazard, resetting recurrence raised mean regret to 0.03215 and reversing probe signs raised it to 0.20672. Exchanging opposite donor states after a probe changed 58.01% of the 128 repair decisions on average after two blank updates. This donor statistic uses the selected hazard only, even where repeated in the held summary.

## Active decisions

Means over 16 paired training seeds, 2,048 fresh episodes per condition per seed. Entries are realized tokens per step after probe and write costs. Small sample differences from the exact E-I expectation of 0.473087 are expected. The last column uses the fixed three-trial interval selected by E-I for the first row.

| Hazard and price | Primary | Bayesian | Fitted table | Reward RNN | Interval 3 |
|---|---:|---:|---:|---:|---:|
| 1/8, 1/4 | .472841 | .473262 | .473262 | .472289 | .454381 |
| Same, sources exchanged | .472856 | .473262 | .473262 | .472363 | .454381 |
| 1/16, 3/16 | .522149 | .524320 | .506796 | .522339 | .516193 |
| 1/64, 5/16 | .539891 | .549309 | .539569 | .545985 | .505949 |
| 1/8, 3/16 | .497367 | .498129 | .498128 | .497041 | .476285 |

The primary probed on 35.76% of trials at the selected cell. It gained 0.01846 over interval 3. No seed cleared the 0.005 advantage over the fitted table or the paired network trained on informative delayed repair rewards. Four seeds (400, 403, 404, 406) missed the active transfer bound, all in the low-hazard, expensive-probe condition. Seed 400 lost 0.07080 per step there. Reported passes do not imply universal robustness.

## Interpretation and next question

Every matched external-service decision and payoff agreed. The passive exact controller has zero regret by construction. Tests 15 and 16 expose those structural limits. No number of extra seeds can identify an internal referent from these observations alone. The learned component forecasts a supplied source bit. The active planner, source interface and exact continuation values are supplied. Source swaps test symmetry only. This screen cannot establish independent reflective self-modelling.

E-K should return to false contents. Ask whether predicting the actual reader of a learned memory while acting on the current world can survive never-true writes, independent world changes and reader changes. Explicitly include a factorized lookup competitor and an independently varying external reader. Check which effects a simpler policy can reproduce before interpreting accuracy or a causal dissociation.
