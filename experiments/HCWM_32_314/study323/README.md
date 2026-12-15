# HCWM 3.23 | A learned reliability rule with a simpler rival

[Plan](PLAN.md) · [Criteria](criteria.csv) · [Pair means](pairs.csv) · [Intervals](summary.csv) · [Weights and per-run data](checkpoint.zip) · [Execution](RUN_LOG.md)

**The selector identified the active channel in 90.31% of matched episodes** (95% interval 89.01–91.60%). The previous 3.22 selector scored 60.47% on these episodes. The paired gain was 29.83 percentage points [28.83, 30.83]. All seven reliability bounds passed. The eight-step count rule still led by 4.68 points [4.39, 4.97], so the stronger comparison failed.

## What the test isolated

Keep the commands and reported movements fixed. Reverse the active channel throughout an episode and invert the sensor as well. The resulting histories can differ only through the answers and checking decisions that actually occurred. This requires the learner to use evidence beyond the current movement. Removing those outcomes as well forced identical inputs and exactly 50% balanced channel accuracy.

3.23 multiplied every subset of the six signed historical inputs and combined the summaries with all products of the two current inputs. This allows the learner to weight relationships such as whether a predicted response matched an observed one under particular movement conditions. It learned from realized payoffs. The experiment still supplied body-specific maps and the four possible channel and map combinations.

| Condition | 3.23 | 3.22 | 3.23 without movement | Eight-step count |
|---|---:|---:|---:|---:|
| Normal movement | 90.84% | 60.62% | 60.28% | 95.02% |
| Inverted throughout, matched movement | 89.77% | 60.33% | 59.85% | 94.95% |
| Both polarities, equal weight | 90.31% | 60.47% | 60.06% | 94.98% |
| Polarity changes with probability .04 | 79.72% | 60.60% | 60.28% | 81.94% |
| One reversed observation plus the query | 29.55% | 60.56% | 60.28% | 9.98% |
| Four reversed observations plus the query | 65.38% | 60.56% | 60.28% | 50.03% |
| Eight reversed observations plus the query | 75.14% | 60.56% | 60.28% | 95.08% |

The final three rows compare matched histories with different reversal durations. Both the learned and count rules were vulnerable shortly after the reversal. A true switch on the last step and a false report without a switch had identical evidence. Accuracy was 87.17% on the true switch and 12.83% on the false report, averaging exactly 50%.

Correct channel and map together reached 88.94% in the balanced test. On cases where the two bodies differed on only one of the answer or check decisions, action accuracy was 82.85% against 66.72% for a direct payoff regression. The gain of 16.13 points [15.25, 17.01] is evidence against that specific comparator. A simple count still did better at identifying the active channel. The result supports functional reliability tracking with supplied maps. Independent Level 9 remains unresolved.

## Reproduce

Use a clean checkout and run from experiments/HCWM_32_314. Each of the eight previously studied evaluation pairs contributes one observation after averaging four initializations. The twelve conditions reuse the same 65,536 fresh evaluation episodes. The intervals are nominal. The checkpoint archive includes the twelve fitted regressions, training traces and per-initialization data.

```bash
JOBS=4 bash study323/run.sh
(cd study323 && sha256sum -c outputs.sha256)
```
