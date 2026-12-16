# HCWM 3.38 | The agent changed which test it trusted, but recovery was slow

[Prospective plan](PLAN.md) · [Decision criteria](results/criteria.csv) · [Methods](results/panels.csv) · [Phase scores](results/stages.csv) · [Timing](results/latency.csv) · [Reproduction and failure log](RUN_LOG.md)

**The primary test failed.** Across all 40 models, learning from earlier outcomes improved reward over the best fixed strategy in the matched experiment. The mean gain was **0.80 net points** (nominal paired 95% interval 0.76 to 0.84). The threshold set before evaluation was **1.03 points**. When the original 3.37 failure returned, the adaptive agent earned **0.39 points less** than a policy that kept trusting the original test. Independent Level 9 remains unverified.

## What did the agent detect?

A sensor and a memory can each corrupt a signal. In [3.37](../study337/README.md) the agent could pay to write known bits directly to memory. If that test bypassed the sensor, its result helped the agent choose whether to protect memory or replace the sensor. When the route silently changed, the agent kept paying. Each lifetime ended after one payoff, leaving no opportunity to learn from the mistake.

Here each lifetime included 3,072 decisions. A and B were two possible tests. At most one bypassed the sensor. In the main experiment an inactive test produced a fresh random packet with **exactly the same distribution as a useful packet given the ordinary readings**. Its result carried no further information about the current faults. The packet alone could never reveal whether the test was working. The difference lay in how well the packet predicted the eventual payoff of an action.

The agent compared two forecasts of the actual token it received. One used the purchased test result. The other used the original readings alone. Each route accumulated its own weight for the test-based forecast. A switch could happen without any label, clock or signal. The experiment supplied the two forecasts, the weight update, gradual forgetting and occasional paid exploration. The question was whether these ingredients let the agent adapt using its own experience.

![Frequencies of choosing A, B or skipping over the first 512 decisions of each condition](results/choices.svg)

The two middle conditions occurred in either order. Early means the first 32 decisions after a change. Late means the final 192. The percentages include every decision, including skips.

| Hidden change | Behavior measured | Early | Late | Median response time |
| --- | --- | ---: | ---: | ---: |
| Neither test helps | Bought either | 67.01% | 16.94% | 224 decisions |
| Only B works | Bought B | 9.03% | 63.49% | 320 decisions |
| A works again | Bought A | 8.30% | 62.59% | 352 decisions |

The [timing measure](results/lag_by_seed.csv) records the second of two consecutive 32-decision windows with purchases below 30% during an outage or purchases of the working test above 50%. Each window averages 64 lifetimes of one model. All 40 models reached the outage criterion within the first 512 decisions, 39 reached it for B and 37 reached it for restored A. These are group response times. They cannot identify when an individual agent recognized a change. The [chart data](results/trajectory.csv) cover the first 512 decisions, while the late summaries extend to each period's end.

## Why the gain fell short

One point is .01 token after the costs of tests and protection. The [exact calculation](results/opportunity.csv) gave 75.20 points for a policy told which test worked on each decision, against 73.14 for the best policy with current ordinary evidence and the true long-run route frequencies but no clock or past outcomes. The agent captured about 39% of that 2.06-point opportunity. The plan required more than half.

| Main experiment | Net points | Bought either test | Bought an inactive test |
| --- | ---: | ---: | ---: |
| Adaptive forecasts | 73.94 | 52.06% | 11.94% |
| Same update without random exploration | 73.99 | 49.33% | 9.54% |
| Calibrated mismatch counts with the same update | 73.70 | 49.81% | 11.53% |
| Best fixed strategy | 73.14 | 73.76% | 36.87% |
| Frozen trust in A | 73.13 | 75.27% | 37.62% |
| Direct reward tracking | 72.40 | 20.48% | 7.49% |
| Never buy | 71.80 | 0% | 0% |

The agent gained most when B alone worked, earning 74.67 points against 69.97 for the fixed strategy. When A returned, the agent earned 74.53 against 76.29. Delayed recovery mattered. The first 32 decisions after restoration yielded only 71.32 points. Late in that period, performance rose to 75.50.

**State intervention.** Exchanging the historical weights for A and B before a single decision preserved every purchase indicator. Mean net reward fell from 73.94 to 71.00 points. This intervention was repeated on the original histories without changing later decisions. The learned weights affected which test was used. A passive copy receiving the full active transcript and the same updating rule reproduced the terminal choices and final weights exactly.

## The original 3.37 failure remained costly

Here the disabled route really went through the external sensor again. B was always ordinary. Both middle periods were one continuous outage, with no alternative useful test. The adaptive policy saved money during the outage but gave up more reward while A worked.

| Original failure condition | Adaptive | Frozen trust in A | Difference in points |
| --- | ---: | ---: | ---: |
| A working initially | 74.99 | 76.32 | −1.33 |
| Outage, interval labelled alternative | 70.68 | 69.95 | +0.72 |
| Outage, interval labelled outage | 70.65 | 69.93 | +0.73 |
| A restored | 74.62 | 76.31 | −1.68 |
| Whole lifetime | 72.74 | 73.13 | −0.39 |

Differences use unrounded scores. All 40 adaptive models earned less than the frozen comparison here. An ordinary repeat can still carry information about the overall fault rate. The update compared a working memory test with ignoring the extra result. It had no distinct forecast for a test passing through both stages. This is a possible explanation for persistent purchases. The original and matched panels also differ in whether B ever helps, so their difference cannot isolate the effect of the packet distribution.

## Additional checks and interpretation

- **New decision.** Given the option to take a guaranteed .72 token instead of steering, the agent accepted it 63.03% of the time. It gained just 0.007 points over the fixed strategy (nominal interval −0.004 to +0.017). Transfer remains unresolved.
- **No useful route.** The agent still bought tests 18.10% of the time and earned 0.45 points less than never buying. With A always useful it lost 0.65 points to frozen trust in A.
- **Simpler controls.** The adaptive model led the direct reward tracker by 1.55 points and the mismatch table by 0.25. Removing random exploration while retaining forgetting improved the score by 0.04 points descriptively. These comparisons do not establish that a reflective self-model is needed.

A clean replay reproduced all 22 files byte for byte. The [execution record](RUN_LOG.md) includes the first attempt's CSV reporting failure and verification of the 200 unchanged raw seed files.

The [primary gate](results/criteria.csv) stayed closed. Eight of ten secondary statistics crossed their individual Holm-adjusted cutoffs. **None count as confirmed under the plan.** The two unsuccessful comparisons were the original rerouting problem and transfer. [Paired values](results/paired.csv) and [intervals](results/intervals.csv) include negative results. Each of the 40 seed means averages 64 distinct lifetimes per condition. The same draws are shared across methods and conditions.

## Proposed next test

For 3.39, separate the cause of failure from the availability of a backup test. Cross both kinds of failed response with B available or absent, keeping the switch schedule, trial draws and costs matched. Add a third forecast using the ordinary-route model already learned in 3.37. Freeze the current two-forecast agent as a comparison. Measure what each policy saves during failure and what it gives up when A works again. Set the new criteria before evaluation and keep this negative result unchanged.
