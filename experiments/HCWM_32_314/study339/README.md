# HCWM 3.39 | The agent stopped buying a failed test sooner, then hesitated when it returned

[Prospective plan](PLAN.md) · [All eleven tests](results/criteria.csv) · [Phase results](results/phases.csv) · [Four conditions](results/scores.csv) · [Reproduction and data](RUN_LOG.md)

**The primary reward test passed. The full recovery criterion failed.** When A silently became an ordinary sensor reading and no alternative worked, all 40 models earned more with three forecasts than with the unchanged 3.38 update. The mean gain was **0.745 net points** (nominal paired 95% interval 0.709 to 0.780), above the 0.469-point threshold. Eight of ten secondary tests passed. The misses were early reuse of the restored test and the intervention exchanging the two possible explanations for failure.

The largest gain came from cutting unnecessary tests. Across the entire outage, the agent paid for either test on **6.64%** of decisions, down from **46.42%**. After A returned, it used A on **29.39%** of the first 192 decisions, below 3.38's **34.51%**. That early hesitation prevented a full pass under the original criteria.

## What changed?

In [3.38](../study338/README.md) the learner weighed two forecasts. A test might deliver a useful reading of memory, or its output might add nothing to the ordinary evidence. There is a third possibility. A test can pass through the sensor again, producing an ordinary repeat. That reading can tell the agent something about overall noise even when it cannot distinguish a sensor problem from a storage problem.

The [3.37 models](../study337/README.md) had learned to predict ordinary repeats. We added that forecast to the competition and let both the reading and its success at predicting the observed token update the weights. The agent received no fault label, clock or change signal. We supplied the possible explanations, the updating rule, the planner and occasional exploratory purchases. We restored the same 40 models for both algorithms and used new observations and payoffs.

![Use of A during failure and after restoration with no working alternative](results/choices.svg)

The top row shows a real rerouting through the sensor. The bottom row shows a sham that looks exactly like a working test given the ordinary readings, but has no further predictive information. Each row compares policies on identical physical draws. The left and right plots have different time origins.

## Stopping and restarting are different decisions

In the original rerouting case A was initially useful, then failed for about half a lifetime and returned for the final quarter. B was purchasable but never useful as an independent memory test. Scores subtract both test and protection costs. A point equals .01 token.

| Period | Three forecasts | Two forecasts | Frozen trust in A |
| --- | ---: | ---: | ---: |
| A working initially | 75.64 | 75.00 | 76.28 |
| A failed | 71.67 | 70.65 | 69.93 |
| A restored | 75.01 | 74.70 | 76.31 |
| Entire lifetime | **73.50** | **72.76** | **73.13** |

The adaptive agent still lost 1.30 points to frozen trust during restoration. During failure, it saved enough to beat frozen trust by 0.377 points across the full lifetime. The [known-law calculation](results/opportunity.csv) valued advance knowledge of routing at 0.937 points above the best fixed strategy in this cell. Half that difference set the threshold before evaluation. The primary comparison used the actual 3.38 adaptive agent.

| Descriptive response time, in decisions | 3.39 | 3.38 |
| --- | ---: | ---: |
| Sustained drop in A use below 30% after failure | 96 | 432 |
| Sustained rise above 50% after restoration | 288 | 320 |

Each [latency](results/latency.csv) is the median across fits of the end of the second consecutive 32-decision window meeting the target. Each window averages 64 lifetimes. For 3.38, ten fits had yet to reach the failure criterion and one had yet to reach the restoration criterion after 512 decisions. The corresponding [censor flags](results/lag_by_seed.csv) are all zero for 3.39.

These measures explain the apparent contradiction after restoration. The new agent started much lower, then caught up. The first 192 decisions show a **5.11 percentage point deficit** in A use (nominal interval −6.68 to −3.54). The final 192 show 67.48% use versus 63.02%. Crossing 50% sooner was descriptive. It does not override the registered early-use failure.

## Did the agent identify how the test changed?

Over the final 192 decisions of failure, the largest pre-choice weight for A identified the correct one of three states on **91.02%** of decisions (90.47 to 91.56), averaging the four conditions equally. The evaluator included skips and required a choice among live, sham and repeat. This is a conditional score late in a known failure window. It does not measure detection accuracy across a whole lifetime.

| Inactive reading | Temporary useful B | Correct state late in failure | 3.39 net | 3.38 net |
| --- | --- | ---: | ---: | ---: |
| Ordinary repeat | No | 99.47% | 73.50 | 72.76 |
| Ordinary repeat | Yes | 96.83% | 74.34 | 73.45 |
| Matched sham | No | 89.40% | 73.13 | 73.16 |
| Matched sham | Yes | 78.36% | 73.93 | 73.96 |

**The intervention qualified the identification result.** We exchanged the weights for sham and repeat while preserving the probability that a test worked. The original agent scored 0.012 points below the exchanged version in the primary setting. The planned advantage failed. This was a one-decision intervention on existing histories, so it does not test how the inactive explanations affect learning over many steps. The experiment shows that the agent tracked failure type. It gives no positive evidence that keeping the two failure weights separate at decision time improved reward.

## What explained the earlier difference between environments?

The earlier environments changed two things together. We crossed the reading type with the opportunity to buy a useful B during one of the two middle periods. This kept A's schedule, costs and physical outcomes matched. Using the same frozen comparator throughout, the [factorial contrasts](results/factorial.csv) give the following descriptive changes in net advantage.

| Change, averaged over the other factor | 3.38 | 3.39 |
| --- | ---: | ---: |
| Make B temporarily useful | +0.747 | +0.820 |
| Change inactive readings from repeats to shams | +0.447 | −0.393 |
| Combined difference between the two historical settings | +1.194 | +0.426 |

Both factors contributed to the old contrast on fresh data. A working alternative helped both algorithms. The new method did better with ordinary repeats than with the statistically matched shams. Both ports used the assigned inactive law, including B during startup, so the reading-type effect includes information gathered from B.

## What simpler strategies explain

- In the original rerouting setting the new model beat direct reward tracking by **1.355 points** and a calibrated count implementation of the three forecasts by **0.221**. A simpler count strategy thus came close.
- Updating long-run weights only from token likelihoods cost **0.732 points** under ordinary rerouting. Updating only from packet frequencies did 0.075 points better than the full method there, a descriptive comparison. Changes in packet frequencies can make this particular failure detectable without tracking subsequent rewards.
- With a matched sham and temporary B, using both sources gained **1.576 points** over packet-only updating. The new policy was within the prespecified 0.25-point noninferiority margin relative to 3.38. A passive copy receiving the same evidence reproduced the active terminal decisions and final weights exactly.

A clean replay reproduced all 26 files byte for byte. The [execution record](RUN_LOG.md) documents the published code, saved states and reproduction steps.

The [paired estimates](results/paired.csv), [intervals](results/intervals.csv) and [adjusted decisions](results/criteria.csv) include all failures. Each of 40 independent model seeds contributed a mean over 64 fresh lifetimes of 3,072 decisions per cell. The four cells share draws, so they are paired observations. Intervals are nominal. Ten secondary decisions used Holm correction after the primary test.

## Interpretation and next question

**Independent Level 9 remains unverified.** An agent with supplied hypotheses learned when its own diagnostic was misleading. Ordinary statistical inference remains a plausible explanation, and early restoration still cost reward.

A useful next study would hold the total retest budget fixed and compare the current schedule with one that learns when another check is worthwhile. Vary outage duration without warning and include permanent failures. Compare the first 192 restored decisions, the cost of unnecessary retests and net reward over the entire lifetime. To isolate the role of failure identity during learning, compare the full learner with one that merges inactive explanations throughout its history.
