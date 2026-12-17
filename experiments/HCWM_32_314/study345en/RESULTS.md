# HCWM 3.45E-N | The reader's pre-update margins have decision value

All 12 checks passed. This is a feasibility result. An agent observing the profile of the reader's initial scores could anticipate interference that was unpredictable from its previous choices. A generic linear update formula accounts for the entire effect.

[Design](PLAN.md) · [Panels](results/panels.csv) · [Checks](results/checks.csv) · [Reproduction](RUN_LOG.md)

## What the update revealed

Over 294,912 configurations, 110,592 meet the primary restriction that world, stored item and training item are all different. The stored item was never true in the constant-world interpretation. The training example updates a shared weight and can therefore change a response on an item which was never trained directly in that episode.

| Learning rate | Best public accuracy | Independent profile | Full profile | Best public repair reward | Full profile repair reward |
|---|---:|---:|---:|---:|---:|
| .15 | 100% | 100% | 100% | .75000 | .75000 |
| .30 | 68.75% | 65.625% | 100% | .75000 | .83594 |
| .45 | 68.75% | 65.625% | 100% | .75000 | .83594 |
| Pooled | 79.17% | 77.08% | 100% | .75000 | .80729 |

Revealing only the trained item's margin adds no decision value on the primary panel. Flipping only the queried margin changes 41.67% of reader choices and leaves all corresponding world-item responses intact. There is no benefit of margin access on this panel at the smallest update rate. The pooled gain is 20.83 percentage points in prediction and 0.05729 tokens in repair.

## Why this does not establish Level 8

For any query, take its old score vector and add the learning rate times its input overlap with the training item times the training residual. This generic forward calculation matches every post-update score exactly, including the intervention cases. Access to private evidence has value even for a first-order algorithm. The private profile, four possible contents and training rule are supplied. No metacognitive network was trained in this audit.

## Next experiment

Test whether a learner using local score signals can generalize across unseen initial reader assignments and withheld combinations of margins. Include the exact forward computation and a fitted rule using only the margin of the query, the margin of the trained item, the learning rate and observable equalities. Separate performance on changes from performance on cases with unchanged responses.
