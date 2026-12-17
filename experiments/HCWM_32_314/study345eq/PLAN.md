# HCWM 3.45E-Q | Is an informative update probe worth buying?

**Prospective exact identifiability audit** · Parent `1413799ae229307ea947962eb49f336a1fc619c6`

## Question

E-O trained only at update rates .15, .30 and .45. E-P showed that many switch locations fit those observations. Before training another network, ask whether an agent can profitably choose a reader-update probe that distinguishes those rules, and whether ordinary interval search is already sufficient.

## Frozen finite model

The hidden switch threshold is uniform on `.17, .19, .21, .23, .25, .27, .29`. Every rule predicts no switch at .15 and a switch at .30 and .45, so the earlier training observations have likelihood one under all seven rules. A probe chooses one of `.18, .20, .22, .24, .26, .28` and observes whether the reader switches there. The episode then scores eight forecasts at each of those six rates, for 48 forecast decisions. A correct forecast earns one token. The controller may buy at most two probes, and the second choice may depend on the first result. Probe prices are `.25, .50, .75, 1.00, 1.25, 1.50, 2.00` tokens per episode.

Exact dynamic programming operates on subsets of the seven thresholds. It may stop probing at any node. Ties prefer stopping, then the lower probe rate. The registered cell is the qualifying price with the largest gain over the best fixed plan, breaking ties toward higher price. A cell qualifies only when exact active control gains at least .05 token per forecast over no probing and .005 over the best fixed plan, while using strictly more than 1.05 and less than 1.95 probes in expectation.

## Comparators

- no probing, which uses the majority prediction at every forecast rate
- the best fixed plan chosen before any outcome, including zero probes, any one probe, or any unordered pair of probes
- greedy interval search, which chooses the probe giving the most even split of the current threshold set and stops when that probe has no positive expected value
- a finite subset table implementing the exact dynamic program
- an observationally identical external-service threshold

Fixed and greedy plans receive the same threshold family, rates, prices and stopping option. The external-service result is calculated through a separately named call and must agree exactly. These are structural controls.

## Frozen checks

1. All seven rules agree at all three E-O training rates.
2. Passive forecast accuracy is below .85.
3. At least one price qualifies under every registered value and probe-use condition.
4. The selected active gain over no probing is at least .05 per forecast.
5. The selected active gain over the best fixed plan is at least .005 per forecast.
6. The selected expected probe count is strictly between 1.05 and 1.95.
7. Exact active value weakly exceeds the best fixed plan at every price.
8. Exact active value weakly exceeds greedy interval search at every price.
9. Greedy interval search is within .005 per forecast of exact active at the selected price.
10. Some first-probe outcome changes whether or where the second probe is bought at the selected price.
11. The finite subset table equals the dynamic program at every reachable state.
12. The separately evaluated external-service values and policies are identical.

If no price qualifies, stop before a neural E-R and preserve the result. If a price qualifies while checks 9, 11 and 12 pass, the task has value but generic active rule identification remains sufficient. A later learner test must retain interval search and the external service, and cannot establish Level 8 by itself. This audit contains no neural training and no independent confirmation. Publish and verify all source bytes before execution. Publish and verify first results before replay.
