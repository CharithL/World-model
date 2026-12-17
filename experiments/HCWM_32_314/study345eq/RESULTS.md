# HCWM 3.45E-Q | Active identification is valuable but did not qualify

Six of twelve checks passed. No price met the registered probe-use condition, so E-Q stops before a neural E-R on this task. The first run and replay reproduced all five CSV files and the console log byte for byte.

[Protocol](PLAN.md) · [Checks](results/checks.csv) · [Grid](results/grid.csv) · [Policy](results/policy.csv) · [Replay](RUN_LOG.md)

## Exact result

The seven possible update rules agree at every E-O training rate. Without probing, forecast accuracy is 71.43%. Exact active control bought two probes at each registered price. Its accuracy after probe costs ranged from 91.82% at cost .25 to 84.52% at cost 2.00. It exceeded no probing by 0.13095 to 0.20387 token per forecast and exceeded the best fixed plan by 0.02381 at every price.

| Probe cost per episode | Exact active | Best fixed | Greedy interval search | Expected probes |
|---:|---:|---:|---:|---:|
| .25 | .91815 | .89435 | .91815 | 2.00 |
| 1.00 | .88690 | .86310 | .88690 | 2.00 |
| 2.00 | .84524 | .82143 | .84524 | 2.00 |

The preregistered qualification required a probe count strictly between 1.05 and 1.95. None qualified. The second probe was valuable in every branch throughout the registered cost range. The selected-cell checks therefore fail by construction rather than being evaluated on a post hoc cell.

## Interpretation

Information about the update rule has substantial decision value. Greedy interval search and the exact finite-state table match the optimal controller. The external-service calculation is identical. These results establish neither a special self-model nor a learned model. Extending the price grid after observing this result could manufacture a contingent region and would constitute a new exploratory task. The registered E-Q task is closed as a negative result.

The next study should return to the core false-representation criterion. It should require simultaneous world action and counterfactual prediction of a learned reader under never-true contents, while learning which internal variables encode the reader and content. A successful learner must transfer to unseen content compositions and reader updates. Exact generic forward computation, discovered-factor models, direct lookup, copy, reward-only and matched external controls remain explicit. The scientific question is whether the learned latent state supports the complete causal double dissociation, not whether it beats an oracle.
