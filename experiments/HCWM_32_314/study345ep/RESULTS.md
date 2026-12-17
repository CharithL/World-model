# HCWM 3.45E-P | The networks often predicted a switch too late at .23

All 16 archived E-O networks and tables reproduced their .23 and .40 scores. The sweep covered 39 rates and 1,437,696 predictions. Eight of ten descriptive checks passed. This post hoc diagnostic reused the same trained networks. It supplies no independent replication of a learning effect.

[Plan](PLAN.md) · [Checks](results/checks.csv) · [Error counts](results/errors23.csv) · [Rate sweep](results/rates.csv) · [Crossings](results/crossings.csv) · [Replay](RUN_LOG.md)

## What went wrong

At rate .23 the original reader changed its action in 9,216 of 36,864 decisions. The predictor missed 2,048 of these changes, for 77.78% accuracy when a change occurred. It also switched prematurely 46 times. Late predictions account for 97.80% of all 2,094 errors at that rate. No error involved a third action. The table missed 2,664 decisions. The analytic calculation matched every true action across the grid.

| True threshold | First true grid point above threshold | Mean first predicted point across seeds | Seeds meeting directional criterion |
|---|---:|---:|---:|
| .20 | .21 | .2220 | 8/16 delayed by .01 or more |
| .25 | .26 | .2607 | 0/16 early by .01 or more |

All eligible histories showed one monotone transition. For both types the training data offered rates below and above the transition but no intermediate rate. A learner can fit all three training rates while switching at a different location. The sweep localizes the errors, but the two directional criteria failed. The delay at one selected rate is not a reliable estimate of the average displacement in every network.

## Decision for E-Q

The plan specified a continuous-training follow-up if tests 5–8 passed. Test 8 failed. Do not treat that branch as qualified. No reversal or third-action pathology was found either. The remaining question is what the observations actually identify. Start with a new prospective comparison of indistinguishable update rules that agree on all E-O training observations but diverge between rates. Quantify the value of a probe chosen by the agent to discriminate the rules before training another learner. Include an exact rule-selection or interval-search control. Keep this separate from the eventual claim of learned, independent modelling of a fallible representation. Perfectly predicting a supplied circuit by generic score arithmetic remains insufficient.
