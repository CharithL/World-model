# HCWM 3.28 | The information was available, but the payoff signal was weak

[Protocol](PLAN.md) · [Identity by seed](results/channels.csv) · [Choices by seed](results/scores.csv) · [Intervals](results/summary.csv) · [Criteria](results/criteria.csv) · [Weights](results/models.zip) · [Execution](RUN_LOG.md)

The reward-trained recurrent selector identified the controlling body **53.49%** of the time. With training identities supplied to a separate copy of the same architecture, accuracy reached **85.28%**. This rules out a lack of informative observations as a complete explanation for this particular failure. It does not establish that the old 3.24 observation set was sufficient. Both copies here received the scores of both controllers as they acted.

| Test on fresh episodes | Identification | Nominal 95% interval |
|---|---:|---:|
| Reward-trained online selector | 53.49% | 52.93–54.05% |
| Reset before the last observation | 55.02% | 54.61–55.42% |
| Hide last four outputs and scores | 50.15% | 49.89–50.42% |
| Swap the two score streams | 46.42% | 45.86–46.99% |
| Replace the final state with the opposite history's state | 46.51% | 45.97–47.04% |
| Replace the state four observations earlier | 53.38% | 52.94–53.82% |
| Replace the state with a random donor | 50.03% | 49.82–50.24% |
| Separate identity-supervised selector | 85.28% | 84.96–85.60% |
| Fixed eight-step count | 84.47% | 84.27–84.67% |
| Bayesian filter given the simulator laws | 92.29% | 92.02–92.57% |

The state replacement reduced accuracy by 6.98 points [5.95, 8.02]. The reduction exceeded that for a random donor by 3.52 points [2.84, 4.20], less than the planned five points. Resetting immediately before the last observation actually improved reward-trained accuracy by 1.53 points. Earlier state was influential but did not give the intended durable benefit. The score and output mask over four steps left an advantage of 0.04 points [−0.29, 0.36] over resetting at the gap.

On episodes where the two bodies ranked options in opposite directions, the reward-only model scored 52.38% and 52.19% for majority and parity answers. Checking scores were 49.91% and 49.83%. None of the fourteen planned bounds passed. Even supplying training identities produced only 54.07% and 55.19% on the two check decisions. Choosing a channel is only one part of anticipating a response.

Only the selector operated from a 16-unit recurrent state. The frozen base value estimator still used recorded similarity to past observations. After sixteen updates the selector received the query command and movement. It had no access to the realized query response. The Bayesian filter knew the simulator's transition and action rules. The identity-supervised diagnostic used privileged labels during training and never supplied parameters to the reward learner. All intervals use the eight held-out pair means.
