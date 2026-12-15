# HCWM 3.33 | Choosing a check helped, but a direct rule did just as well

[Prospective plan](PLAN.md) · [Audit](results/feasibility.csv) · [All methods](results/means.csv) · [Intervals](results/intervals.csv) · [Tests](results/criteria.csv) · [Memory faults](results/memory.csv) · [Reproduction and data guide](RUN_LOG.md)

**Every one of 40 independently trained agents earned more when it chose which checks to make on each trial.** Compared with receiving the same checks reassigned across trials, the gain was **2.63 reward points** (paired 95% interval 2.57 to 2.69). This missed the prespecified five-point threshold. A direct policy that learned how much reward to expect from a check performed almost identically. Independent Level 9 remains unverified.

## What the agent learned

An agent steered toward a target on two axes. A hidden change could reverse an actuator. Its sensors could be inverted or noisy. Two memory copies of a past reading could become corrupted independently. The agent could skip a check, rest to observe the drift, move on one axis while observing the drift on the other, or move on both. It then chose the steering command. Each check cost reward.

No controller predictions, identity labels, body maps or previously learned weights were supplied. In four batches of 32,768 interactions each agent learned tables predicting readings and the payoffs of actions it actually took. A supplied planning rule used those predictions to choose a check. The agent had one opportunity to check per trial. Its learned tables persisted across trials, and its two memory copies belonged to the current trial. This design does not test spontaneous development of the memory or planning architecture.

## What the controls show

One reward point equals 0.01 of the maximum gross token reward. The table shows mean reward after costs across both prices and all eight disturbance conditions. These are reward scores, not percentages of correct choices.

| Method | Net points | What it tests |
| --- | ---: | --- |
| Ideal observer | 80.688 | Knows the distribution, infers the state from the same evidence |
| Independent passive observer | 80.623 | Receives the exact active transcript without choosing checks |
| Active prediction and planning | 80.622 | Selects the check from its own evidence |
| Direct payoff policy | 80.618 | Estimates the payoff of each check directly, with the same terminal motor policy |
| Simple disagreement rule | 79.648 | Repeats a reading when copies or movements conflict |
| Reassigned active checks | 77.991 | Same numbers, types and costs, reassigned within goal and disturbance condition |
| Random checks | 76.036 | Same purchase count with uniform probe types |
| No checking | 75.287 | Acts on initial evidence alone |

**Choosing informative evidence and using that evidence are different abilities.** The agent gained 5.33 points over never checking, 4.59 over random checks and 2.63 over the budget-matched reassignment. The last comparison was primary. In a separate control, a passive observer that received the same measurements as the active agent could make equally good use of them. Replaying the exact transcript through the identical motor rule also produced exactly the same decisions, as required.

The active and direct approaches differed by just +0.0039 points (nominal 95% interval −0.0047 to +0.0125). The active agent also trailed the ideal observer by only 0.067 points. Compared with the observed reassigned baseline, even that observer scored only 2.70 points higher. This leaves little room to reach five points on this task with this baseline. A new policy might change its own matched baseline, so the comparison does not establish a universal upper bound.

At the low price the agent checked on 86.31% of trials. At the high price it checked on 29.64%. The disagreement rule obtained slightly more gross reward overall, but paid for enough unnecessary checks to lose 0.97 net points. See [price breakdown](results/costs.csv) and [all disturbance panels](results/panels.csv).

## A blind spot in error forecasting

Corrupting memory increased the fraction of axes checked by resting by 37.61 percentage points. More frequent actuator changes increased movement checks by 13.74 points. Before any optional measurement, the agent's forecast of token success had a Brier score of 0.1695, versus 0.1866 for a fixed reliability estimate. Lower scores are better. These figures are descriptive because the primary gate failed.

The [matched memory test](results/memory.csv) compared each affected axis with the same undamaged case, holding the physical state, sensory noise, goal and reward noise fixed. The error is a missed token for the provisional action **before checking**. The changes below are relative to the undamaged version.

| Damage to the two stored copies on an axis | Change in predicted error | Change in actual error |
| --- | ---: | ---: |
| Neither copy flipped | 0.00 pp | 0.00 pp |
| One copy flipped | +31.44 pp | +33.44 pp |
| Both copies flipped | +0.005 pp | +67.48 pp |

**Agreement can conceal an error.** When both bits flipped, the provisional command on that axis always reversed. Confidence barely changed. The agent responded to disagreement, but could not reliably recognize mutually consistent false memories.

There is a structural reason for caution. Before a fresh check, two reversed copies can mimic intact copies from a world with the sensor and both earlier and later actuator directions reversed. Those reversals cancel in both movement readings. With the symmetric sign priors, the stored pair supplies no independent indication of this common error. A new rest measurement can help. This comparison does not establish a general inability to monitor memory.

## What passed and what failed

The [finite audit](results/feasibility.csv) found four noiseless motion-only signatures and 16 distinct signatures using rest and movement together. The eight disturbance distributions were distinguishable at the population level. At costs .025 and .12, the exact conditional planner beat its best fixed sensing option by 1.46 and 3.53 points respectively. Those are theoretical comparisons with fixed actions, separate from the learned agent's matched control.

The [primary superiority test](results/criteria.csv) failed. The secondary comparisons therefore remain descriptive. Four cleared their individual adjusted thresholds, and the active advantage over the direct policy did not. None was a confirmatory pass under the hierarchy. The independent units were 40 training seeds with separate evaluation draws. Each used 4,096 fresh base trials in 16 paired conditions. Price changes and disturbance variants do not count as independent replications.

The results support **adaptive use of information in a limited control task**. The same behavior is consistent with directly learning the value of a check. The study had no long-term body succession, no independent test of a learned representation of the agent's inference procedure and no selective disruption and restoration of such a representation.

## Proposed next question

Can an agent learn when two agreeing memories share an error if an independent check is available? First verify that a procedurally independent cue can predict a shared failure and that using it is worth its cost. Match the visible task evidence and provisional choice. Compare the same agent against a direct policy with the same inputs and a simple disagreement rule. Preserve a condition where the shared error remains unobservable. Precompute the achievable gain over the actual matched comparator before setting a threshold. This is a proposal for 3.34.
