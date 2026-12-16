# HCWM 3.41 | The learner earned almost the ideal reward but failed two targeting tests

[Plan](PLAN.md) · [Criteria](results/criteria.csv) · [Conditional results](results/cells.csv) · [All strategies](results/means.csv) · [Replay and saved parameters](RUN_LOG.md)

**The primary reward criterion passed. The registered functional criterion failed.** Forty independent fits trained to copy one bit and transferred their acquisition and protection decisions to a two-bit parity goal. On the first decision the learner earned **87.389 points** after costs, versus 83.741 for the optimal policy without testing and 87.399 for the ideal with optional testing. The 3.649-point gain (nominal 95% interval 3.638 to 3.659) exceeded the 1.829-point margin.

| Was the faulty component reused? | Memory fault | External relay fault |
| --- | ---: | ---: |
| Yes | 93.55% | 99.44% |
| No | 53.27% | 50.00% |

Each cell averages over whether the other component was reused. Both private cases missed the 75% criterion. Giving both tests the ordinary path cost the learner 4.565 points. Dropping the route in its final action cost 6.019. A direct payoff table earned 87.363 points, only 0.027 below the rank-one model (adjusted one-sided p = 0.0436). An observer with the same record and fitted readout matched the agent. These comparisons leave ample room for ordinary context inference.

## Why the two failures matter

The [exact task B opportunities](results/opportunity.csv) reveal an incentive problem overlooked by the pooled preflight. When both stages carry over, a selective check earns 14.635 more points than skipping. If only memory carries over, the same check costs 0.753 points relative to protecting it immediately. If only the relay carries over, checking costs 0.502 points relative to immediate protection. When neither carries over checking wastes 2.5 points.

The ideal policy therefore checks only when both stages carry over. When neither does, it leaves both unprotected. When just one is reused it simply protects that stage. In the subgroup where the faulty component is absent, the latter policy protects a healthy stage half the time. **The reward-optimal policy itself scores 50% on both failed criteria.** This is a conflict between two targets, with no implication that every agent must score 50%.

The registered sequence stops here. Keep these misses. A separate diagnosis can ask whether the evidence is useful before the next task's routing is announced. Keep fees and the fault process fixed and compare both orders on fresh data. Treat any success under a different information order separately. No independent Level 9 claim follows.
