# E-X | Both paths carry useful information

The forecast-trained learner used both its shared state and its direct observation path to estimate the value of rewriting memory. The two paths usually agreed on rewriting even when their inputs described opposite decisions. This explains why changing the state could restore a forecast without consistently reversing the choice.

[Protocol](PLAN.md) · [Per-seed results](results/seeds.json) · [Summary](results/summary.json) · [Replay](RUN_LOG.md)

| Prespecified diagnostic | Forecast and reward | Reward only |
|---|---:|---:|
| Shared contribution | 15/16 | 9/16 |
| Same decision in both conflicts | 13/16 | 8/16 |
| State alone sufficient | 9/16 | 4/16 |
| Bypass alone sufficient | 9/16 | 10/16 |

The threshold was 12/16 for each separate finding. Neither path met standalone sufficiency across seeds. In the joint learner mean original choice accuracy with the state alone was 99.23%, and with the bypass alone 97.95%. These averages can obscure failure to get both endpoints right on the specific trials where choice must reverse. No formal between-arm significance test was registered.

## Private memory changes

On optimal flips caused by M, the joint state supplied a mean 49.08% of the true change in gross gain. The bypass supplied 50.92%. The corresponding goal-shuffled means were −16.30% and −17.03%. Goal scores are dependent, so the negative control tests content matching and cannot be interpreted as an independent sample.

When state and bypass came from opposite endpoints, **98.54%** of these memory flips led to rewrite in both directions, 1.46% followed the bypass in both directions, and none followed the state in both directions. In the reward-only control 88.49% led to rewrite in both directions. One partial gain can clear the .25 price even when the other path recommends keeping. This finding concerns the additive gain readout and fixed price. A whole-state swap and the projected E-W edit are distinct interventions.

The state contributes to control, but the evidence does not identify a uniquely necessary forecast mechanism. The reward-only learner also carries goal-specific changes on both paths. A direct first-order policy remains sufficient, and an equivalent external process could generate the same observations. These are the same 16 E-W pairs. No independent confirmation or Level 8 claim. No Level 9 or consciousness inference.
