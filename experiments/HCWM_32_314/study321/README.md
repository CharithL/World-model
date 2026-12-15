# HCWM 3.21 | Tracking the active controller without movement feedback

**The agent could use past answers and checking decisions to recover which controller was active. It still trusted a false movement signal.** With no movement observations, it identified the active channel in 59.01% of episodes (nominal 95% interval 58.71–59.31%). Removing the history of realized answers and checks as well reduced accuracy to 50.06% (49.72–50.41%). The paired difference was 8.95 percentage points (8.55–9.34).

All **12 of 12** lower bounds exceeded the thresholds in the [published plan](PLAN.md). See [criteria and intervals](criteria.csv). The criteria cover missing feedback and recovery. The misleading-cue tests are descriptive and expose a separate weakness.

## When the controller can switch at every step

Two simulated bodies share the same world. The active channel can change with probability 25% at each transition. Each episode has 16 past observations and a final decision. The agent sees commands and predictions from two supplied models applied to both bodies. It never sees the final outcome before choosing. Channel accuracy measures which body is in control. Joint accuracy requires choosing that body and its matching prediction model.

| Movement observations | 3.21 channel | Frozen 3.20 channel | Last reported channel | 3.21 joint |
|---|---:|---:|---:|---:|
| Reliable | 99.11% | 99.88% | 100.00% | 97.25% |
| 20% independently wrong | 79.76% | 79.90% | 80.01% | 77.78% |
| Only current signal reversed | 2.58% | 0.22% | 0.00% | 2.58% |
| Current signal missing | 72.37% | 53.52% | 75.09% | 71.74% |
| Last five missing | 60.03% | 53.07% | 51.48% | 59.59% |
| Last nine missing | 59.72% | 52.83% | 50.06% | 59.25% |
| All 17 missing | 59.01% | 52.67% | 50.00% | 58.50% |
| All 17 missing and all realized outcomes hidden | 50.06% | 49.82% | 50.00% | 40.52% |

The last reported channel gets half credit if no signal exists. When only the current signal was missing, carrying the previous channel forward beat the learned selector. The selector scored 94.61% when control stayed the same on the final step and 5.32% when it switched. That switch is independent of the available evidence.

With nine signals missing, 3.21 beat the frozen selector by 6.89 points. Reversing the order of its history reduced its own accuracy by 8.84 points. Recent observations matter. The new model also has more parameters and trained on missing and noisy feedback, so the comparison with 3.20 cannot isolate the effect of architecture.

## Recovery after one concealed switch

We held the first eight steps fixed, then removed all movement feedback. Each row changes when a single switch happens relative to the same final decision. These are matched branches of the same episodes.

| Observed answer/check pairs since the switch | 3.21 channel | Frozen 3.20 channel |
|---|---:|---:|
| 0 | 14.97% | 20.30% |
| 1 | 42.73% | 24.79% |
| 2 | 50.33% | 30.01% |
| 4 | 65.43% | 42.36% |
| 8 | 84.24% | 68.02% |
| Control with no switch | 85.03% | 79.70% |

An unseen final switch and no switch produce identical inputs and opposite correct answers. The code verified identical channel predictions. The 14.97% and 85.03% scores are complementary. After eight observed outcomes, accuracy on switched episodes reached 84.24% (83.03–85.44%). Hiding those outcomes produced another indistinguishable pair, with 46.33% on switches and 53.67% without a switch. These controls show why a high score on unchanged trials alone cannot establish that the agent knows who is in control.

## Does the information help decisions?

With all movements missing, we scored the choice between acting and taking an outside option when the two bodies disagreed on exactly one event. The direct policy trained on the same returns and made a decision without selecting an identity. The final column supplies the correct assignment and retains the prediction models' errors.

| Task and disagreement | 3.21 selector | Direct policy | Correct assignment |
|---|---:|---:|---:|
| Majority, answer | 58.95% | 54.07% | 94.93% |
| Majority, checking | 57.75% | 52.91% | 90.72% |
| Parity, answer | 56.94% | 53.32% | 86.36% |
| Parity, checking | 56.87% | 51.65% | 87.78% |

The gains over this direct policy ranged from 3.63 to 5.23 points. A simpler explanation remains viable. The selector can compare recent outcomes against supplied predictions using built-in windows of 1, 4 and 16 steps. It receives that history again at decision time. This experiment does not establish persistent internal memory, autonomous construction of the two maps or independent emergence of Level 9.

## Evidence and reproduction

Four selectors and four direct policies learned from 16,384 shared scalar returns without identity labels. We used 65,536 fresh evaluation episodes on eight body pairs held out of selector training but examined previously in 3.20. All conditions reuse these episodes. We averaged initializations within each pair and used paired differences where applicable. Intervals are nominal two-sided 95% Student intervals across eight pair means, conditional on the training set. There is no multiple-comparison adjustment.

- [Initial code and plan](https://github.com/CharithL/World-model/commit/175c95ce539270f25115f1158a354e4279a8b45a) and [corrected source](https://github.com/CharithL/World-model/commit/dddd52fdec5a864e51ef92420460d58c9e0964a1) were each verified on GitHub before execution. The [run log](RUN_LOG.md) records the failed first batch and the correction.
- [Identity summary](identity_summary.csv) and [pair data](identity_pairs.csv) include channel, joint and control measures. Empty entries indicate inapplicable subgroups.
- [Choice summary](choices_summary.csv) and [pair data](choices_pairs.csv) use task 1 for majority and 2 for parity.
- [Checkpoint](checkpoint.zip) contains eight trained policies, eight loss traces and two tables of per-initialization measurements.

In a disposable checkout, install the parent directory's requirements and run from the repository root.

```bash
cd experiments/HCWM_32_314
bash study321/run.sh
(cd study321 && sha256sum -c outputs.sha256)
```

A separate same-machine replay reproduced every CSV and the checkpoint byte for byte. This verifies computational reproducibility with fixed data and seeds.
