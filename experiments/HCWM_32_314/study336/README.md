# HCWM 3.36 | Past experience identified which reading needed a check

[Prospective plan](PLAN.md) · [Exact calculation](results/audit.csv) · [All nine tests](results/criteria.csv) · [Matched conditions](results/conditions.csv) · [Scores](results/panels.csv) · [Run and restart](RUN_LOG.md)

**All 40 independently trained agents gained reward by directing a paid check using their earlier experience.** The gain averaged **9.08 net points** (nominal paired 95% interval 8.99 to 9.17). The pre-training threshold was 4.56. The primary and all eight secondary tests passed. A clean replay reproduced all 18 files byte for byte. The learned model beat both prespecified direct alternatives. A different counting rule can still account for good performance, and the experiment cannot distinguish a memory fault from an input error just before storage.

## Why two apparently identical failures need different responses

A fair sensor sign establishes a reference. The agent also records the effect of a movement. If the reference is unreliable, remeasure it at rest. If the actuator may have changed since the movement was recorded, try the movement again. Each check costs .06 token, and the agent can pay only once. We fixed the final steering rule and let the learner predict which check would pay. There is one axis and one common memory bit, equivalent to two copies that always agree.

The two fault rates vary independently. For a matched pair we put the high rate first on one channel and then on the other. We held the stored signs, target, provisional command and even the realized skip outcome identical across the pair. The histories could differ. No label, warning, prior count, controller scores or fault probabilities were given to the agent. It received 24 earlier tuples of readings and measurement choices, with twelve forced checks of each kind. The learner updated four component probabilities from raw events and learned payoffs from the token for one randomly executed terminal choice per training lifetime.

| Higher failure rate | Missed token if skipped | Chose rest | Chose motion | Missed token after choice |
| --- | ---: | ---: | ---: | ---: |
| Stored reference only | 39.47% | 96.43% | 1.53% | 10.52% |
| Actuator only | 39.47% | 1.34% | 96.68% | 10.45% |
| Both | 47.41% | 46.99% | 50.83% | 40.15% |
| Neither | 7.61% | 13.93% | 14.15% | 8.13% |

“Only” means one channel had a 38% error rate and the other 2%. It does not specify which events actually failed. When both rates were low the checks sometimes introduced errors. With both rates high one new reading frequently left another problem unresolved.

The prespecified selectivity contrast was **95.12 percentage points** (94.93 to 95.31). Swapping in a state from another history with the same rates gave 83.64 net points in the single-high cases. A state from the opposite condition gave 54.67, a loss of **28.97 points** (28.71 to 29.22). The readout and physical draws were held fixed. This establishes causal use of the learned state in choosing which channel to check. Both conditions had similar overall risk, so a single estimate of error probability would omit useful information.

## How much did learning add?

A net point is .01 token after check costs. Scores are on fresh matched trials at the primary price. Reassignment averages every permutation of the agent's checks across its four matched conditions, preserving the full budget and action frequencies. The ideal row uses known distributions on the same sampled trials.

| Method | Base | Changed rates | Equal rates |
| --- | ---: | ---: | ---: |
| Ideal with known rates | 77.91 | 73.94 | 69.57 |
| Learned mixture | 77.86 | 73.88 | 69.39 |
| Tally with cutoff three | 77.57 | 73.52 | 68.90 |
| Direct quadratic payoff predictor | 76.78 | 73.16 | 69.13 |
| Pooled with no history | 69.34 | 70.29 | 69.55 |
| Learned choices reassigned | 68.78 | 69.94 | 69.41 |

Against the pooled learner the base gain was 8.52 points. The Brier score for a missed token without checking improved from .2228 to .2044 (lower is better). Against the quadratic direct predictor the gain was 1.08 points (1.00 to 1.16). Against the supplied tally it was **0.28** (0.22 to 0.35), positive in 38 of 40 seeds. The benefits against these particular competitors do not establish a general advantage over direct strategies.

After the fault rates shifted to 8% and 30% without retraining, the allocation gain remained 3.94 points (3.88 to 4.00). When both rates were 20%, it was −0.02 (−0.07 to 0.03), within the prespecified ±0.5-point equivalence band. In that condition the pooled learner scored 0.16 points higher descriptively. [Seed differences](results/paired.csv) and [intervals](results/intervals.csv) include all comparisons. Intervals are nominal. The eight secondary decisions used Holm correction after the primary gate.

## Why a simple strategy remains viable

**Post hoc algebra, separate from the nine tests.** The published ideal calculation already depends only on the two disagreement counts. In the base panel at price .06 it admits an even simpler decision rule. For k mismatches in twelve checks of one type, the posterior odds of a high rate are

$$
O(k) = (0.3896 / 0.0584)^k (0.6104 / 0.9416)^{12-k}.
$$

The predicted fault probability is $q(k)=.02+.36 O(k)/(1+O(k))$. It increases with k. A fresh check replaces one fault probability by .04. For the higher predicted rate x and lower rate y, the gross improvement from rechecking the higher one is $.92(x-.04)(1-2y)$. This always weakly dominates rechecking the lower one.

- With at most one mismatch on either channel, $q(1)<.04$, so a check cannot repay its cost.
- With at least two on the worse channel, $.15 < q(2) \leq x \leq .38$. Since $y \leq x$, the improvement is at least $.92(x-.04)(1-2x)$. This is concave and exceeds .06 at both endpoints .15 and .38.

Thus **check the larger tally when it reaches two, otherwise skip** attains the ideal expected base decision value at this price. Either choice breaks a tie between equally unreliable channels. The registered comparator used three. No revised threshold was fitted or rescored on these trials. The result shows that learning from raw symbols worked well, while a hand-built two-count solution exists. This deduction does not extend automatically to other prices and rates.

## What remains unidentified

Moving each reference flip to the sensor immediately before writing to a perfectly reliable memory leaves every recorded bit, subsequent observation and token unchanged. Both mechanisms preserve the same physical frame. The coupled identities in [world.py](world.py) check this construction. Identifying the unreliable channel says nothing about which side of the memory write caused the corruption.

The design supplies four mixture components, stable rates across a lifetime, a balanced practice schedule and the steering rule. The terminal choice is active. The practice sequence is assigned. The experiment addresses average reliability in a stable context, rather than detecting specific corruptions in an individual memory. **Independent Level 9 remains unverified.**

A useful next experiment would give the agent a way to test storage independently of sensing. A known internally generated bit could traverse the same memory path without entering through the external sensor. Compare an optional, costly version with a control where the route passes through both stages. Keep the ordinary observations coupled, include a direct policy and a training-calibrated tally, and test whether the agent uses the extra evidence to choose different effective repairs. Retain an indistinguishable control where no probe can isolate the stages.
