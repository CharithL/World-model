# HCWM 3.34 | A warning helped agents check agreeing memories

[Prospective protocol](PLAN.md) · [Two-axis audit](results/audit.csv) · [All seven tests](results/criteria.csv) · [Results by method](results/means.csv) · [Memory errors](results/faults.csv) · [Reversal](results/reversal.csv) · [Run and restart](RUN_LOG.md)

**All 40 agents earned more with a useful warning than with shuffled warnings.** The mean gain was **2.58 reward points** (paired 95% interval 2.53 to 2.64), above the 1.26-point threshold. A simpler policy that learned the payoff of each check directly scored just as well. Independent Level 9 remains unverified.

The gain came from choosing when and how to gather fresh evidence. Giving the warning only to the part of the model that chose the check preserved almost all of the benefit. Giving it only to the part that steered produced essentially no benefit.

## What changed from 3.33?

The [previous study](../study333/README.md) showed that two independently corrupted copies can agree on the wrong answer. Here one storage disturbance could reverse both copies together on 15% of axes. In addition, each copy had a 10% chance of a separate flip. A supplied warning appeared on 80% of disturbed axes and 20% of undisturbed axes. It predicted one cause of failure, without identifying the actual error or prescribing an action.

Each agent learned from 262,144 exploratory bouts. It could pay for one new two-axis measurement, then steer. Resting on an axis remeasured the reference sign. Moving tested the actuator. Each agent faced 16,384 new base trials at the primary price of 0.12 tokens. We reused the same trials under other prices and conditions. The inferential units were 40 independent training and evaluation seeds.

## How the warning affected decisions

On trials with agreeing memories, we changed only the first axis's warning, leaving the world and all other evidence fixed. We retained cases where the initial command stayed the same, including 99.75% of agreeing cases under the useful cue. The change below is the effect of switching on the warning on the chance of paying to remeasure the reference on that axis.

| Relationship learned in training | Change in rechecking | Nominal 95% interval | Result |
| --- | ---: | ---: | --- |
| Useful warning | +68.47 pp | +68.16 to +68.79 | Increased |
| Useless warning | −1.64 pp | −3.84 to +0.56 | Equivalence within ±3 pp unresolved |
| Reversed warning | −68.20 pp | −68.55 to −67.85 | Decreased |

The three rows use separate fits. The [matched intervention table](results/intervention.csv) includes retention and estimates without filtering. In the useful condition the warning also raised predicted error by 25.89 points on the same matched cases. Descriptively, among all agreeing copies the agent remeasured the reference on 97.70% of warned axes and 29.24% of unwarned axes. See [agreement and calibration](results/agree.csv).

## Which errors did the warning fix?

The primary fault analysis isolates axes with a common disturbance and **no independent flips**. The error is a missed token on that axis. Before-check error is the evaluator's outcome for the provisional command. Final error includes all eligible axes, including cases where the agent chose to skip the check.

| Policy or event on those axes | Error before checking | Remeasured reference | Final error |
| --- | ---: | ---: | ---: |
| Cue-blind agent | 85.72% | 51.08% | 47.18% |
| Agent with a useful cue | 85.61% | 83.90% | 25.19% |
| Same agent, warning fired | 85.50% | 97.62% | 15.48% |
| Same agent, warning missed the fault | 86.02% | 29.25% | 63.91% |

The valid-cue agent reduced final errors by **21.99 percentage points** versus the blind agent (paired 95% interval 20.43 to 23.56). The last two rows describe a split of the second row. Neither is a separate randomized test.

**The original blind spot persists for errors outside the warning's scope.** When two independent flips occurred without the common disturbance, the cued agent missed 53.59% of tokens versus 47.12% for the blind agent. That subset was smaller, averaging 278 axes per seed, and this contrast was descriptive. It shows why a cue for one failure process should not be treated as a general test of truth.

## Reward after the cost of checking

One point is 0.01 of the maximum gross token reward. Scores are means in the base condition at the primary price.

| Method | Net points |
| --- | ---: |
| Direct payoff learner with the same inputs | 76.723 |
| Cued learner | 76.717 |
| Cue used only for selecting the check | 76.717 |
| Blind learner | 74.155 |
| Cue used only for steering | 74.153 |
| Trained and tested with shuffled cues | 74.135 |
| Check when any memory pair disagrees | 74.083 |
| Valid fit given shuffled cues only at test | 73.643 |
| Valid fit with checking disabled | 69.918 |
| Blind fit with checking disabled | 69.944 |

The [exact audit](results/audit.csv) gave 76.739 versus 74.219 points for ideal policies with useful versus shuffled signals. Half their 2.520-point gap set the primary margin before training. The observed difference between **learned** policies can exceed this gap. The trained shuffled baseline fell further below its own ideal value. Neither trained policy exceeded its own expected reference score in the primary panel.

The no-check difference of −0.027 points met the ±0.5-point equivalence criterion. The cued planner trailed the direct policy by 0.0055 points, failing the planned superiority test. This comparison shares the terminal motor policy and isolates two ways to decide which check to buy. No formal equivalence test was specified for that comparison.

**Four of six secondary tests passed** after Holm adjustment. The two misses were equivalence for the useless warning and superiority over the direct rule. A small estimated effect from useless cues is insufficient to establish that the agents ignored them. All intervals above are nominal paired t intervals. See [seed differences](results/paired.csv), [bootstrap sensitivity](results/intervals.csv) and [criteria](results/criteria.csv).

## Could an agent relearn a reversed relationship?

In a separate experiment the warning rate stayed at 50% in expectation. Only its association with the common fault changed. The learner retained the most recent four batches. These descriptive results track the same learning process as new experience replaced old experience.

| New bouts after the change | Warning effect on rechecking | Net points |
| ---: | ---: | ---: |
| 0 | +53.29 pp | 72.32 |
| 65,536 | +42.37 pp | 72.82 |
| 131,072 | −0.04 pp | 74.13 |
| 196,608 | −42.02 pp | 75.07 |
| 262,144 | −53.31 pp | 75.20 |

The agents learned the opposite association without a switch flag. The four-batch memory window was supplied, so the timescale partly reflects that choice. Warning frequencies and all continued, useless and reversed controls are in the [reversal table](results/reversal.csv).

The gain also varied with the environment. At the primary price the gain over shuffled cues was 3.07 points in the quiet panel and 1.16 in the volatile panel. At the highest price in the volatile panel it was −0.15 points. The useful cue did not improve every setting. See [all panels](results/panels.csv).

## Implications

The organism learned to use externally supplied evidence about storage reliability, including when its memories agreed. The cue, duplicate memory format and planning mechanism were supplied. No learned internal model of the agent's own reasoning was demonstrated. Ordinary payoff learning accounts for the main behavioral benefit.

**Proposed 3.35, unrun.** Remove the trial-level warning and ask whether the agent learns contextual priors from its own observations and outcomes. Reverse the common sign across contexts, hold the immediate memory contents fixed, measure both atypical and typical errors and retain the symmetric no-information condition. Audit the decision value against matched controls before training. Keep direct, blind, no-check and shuffled-context comparisons.
