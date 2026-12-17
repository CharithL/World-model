# HCWM 3.45E-R | Correction to the exhaustive audit

**Post hoc amendment, locked before re-execution.** The [original study](https://github.com/CharithL/World-model/tree/df86146ba2144fd4d8e041a1cb5698f186a6a8b8/experiments/HCWM_32_314/study345er) reported four unconditional passes. Checks 3 through 6 and their summary values were constants. The original plan follows verbatim below. Score every original check in `original_criteria.csv`, including the original .25 requirement for check 5. Separately report the amended mathematical checks in `checks.csv`. The historical gate cannot be recovered by changing the expected value.

## Estimand and decisions

Use the same 9,216 equally weighted states, with no fitted learner, random draws or seed selection. For each observable tuple, count each target value and take the largest count. Sum these counts and divide by the population size using exact rational arithmetic. Record the observation, target, group count, numerator, denominator and fraction in `ceilings.csv`. No response fields enter the observations unless named. R and E are operative and external map indices.

| Check | Visible | Target | Required equality |
|---|---|---|---|
| 3 | M, R, E | W | 1/4 |
| 4 | W, R, E | R(M) | 1/4 |
| 5 amended | W, R, E, F = 1[M differs from W] | R(M) | 1/2 |
| 6 | W, M, E | each R(i), i = 0 through 3 | 1/4 for every i |

A true memory has M = W. A false one leaves three equiprobable possibilities. Thus the expected fraction correct is 1/4 × 1 + 3/4 × 1/3 = 1/2. Report both strata independently. As diagnostics also score F as the sole input, which discards W and R as well, and the joint panel given W, M, E. Neither replaces a registered check. The summary reports the maximum of the four coordinate ceilings and check 6 tests all four.

## Implementation safeguards and scope

The regression suite checks unequal group sizes, duplicates a single case to break all four expectations and perturbs each decision input separately. These synthetic regression cases never enter the audit. Keep checks 1, 2 and 7 through 14 unchanged. Materialize the table on lexicographic map indices 0 through 17 and default to zero for each action on indices 18 through 23. Infer repair by comparing its current action to the predicted action for W. Evaluate the factorized solution via an inverse map. Rotate the external input explicitly, verify every coordinate changes and count observed response changes. Disconnection is structural. Falsity and repair coincide for bijections, and the constant-world interpretation of never-true contents supplies no temporal evidence about stale memories.

Any original failure remains a failure. Only if the corrected mathematical checks and replay agree may an explicitly exploratory E-S investigate learning under the corrected bound, as separately requested. This does not satisfy the original gate or establish Level 8. On discrepancies preserve the output and inspect before retrying.

---

# HCWM 3.45E-R | Minimal state for world and false-memory counterfactuals

**Prospective exhaustive representational audit** · Parent `b59acd5c49e1d0d920acdc462b7e4186dc8af90f`

## Question

E-K showed that a single reader query can be solved by table completion. E-M showed that reward-based pair discovery can recover the relevant inputs. E-R strengthens the required output before another neural study. What information must a state preserve to act on the current world, predict what its operative reader will do with a possibly false memory, and answer counterfactual queries for every possible memory content?

## Finite task

World W and memory M independently range over four symbols. The operative reader is one of all 24 permutations from memory symbols to four actions. An independently sampled external reader is another permutation. Enumerate all 9,216 combinations of W, M, operative reader and external reader.

The complete response is world action W, current reader action R(M), the four counterfactual actions R(0)..R(3), whether M is false relative to W, and whether rewriting M to W changes the downstream reader action. The full counterfactual panel is scored. The external reader is visible as a matched nuisance but is never connected to the operative output.

## Audits and controls

Partition the 384 W, M and operative-reader triples by their complete required response. Count equivalence classes. Repeat after dropping the counterfactual panel. Compute exact Bayes ceilings when W, M or the operative reader is hidden, and when only the one-bit false flag replaces M. A direct table fitted on 18 reader permutations defaults to action zero on six held readers. A factorized rule that retains W, M and the four reader rows is exact.

Intervene independently by rotating W, rotating M, rotating every operative-reader output, or rotating every external-reader output. Record which response fields change and which must be preserved. The causal criteria concern preservation and directionality, not a demand that truth or repair change on every intervention.

## Frozen checks

1. The full response induces exactly 384 equivalence classes over W, M and operative reader.
2. Removing the counterfactual panel induces fewer than 384 classes.
3. Hiding W limits world-action accuracy to .25.
4. Hiding M limits current-reader accuracy to .25 under a uniform bijective reader.
5. Replacing M by the false flag alone limits current-reader accuracy to .25.
6. Hiding the operative reader limits every counterfactual action to .25.
7. The flat held-reader table achieves at most .25 mean reader accuracy.
8. The factorized W, M and reader rule is exact on every response.
9. Changing M preserves world action and the complete reader panel on every case, while changing the current reader action on every case.
10. Changing W preserves the current action and reader panel on every case, while changing world action on every case.
11. Changing the operative reader preserves W and falsity on every case, while changing all five reader-action outputs on every case.
12. Changing the external reader leaves every required response unchanged.
13. Never-true cases constitute exactly three quarters of the state space.
14. Current-query accuracy and repair accuracy are both at most .25 for the held flat table on never-true cases.

If checks 1–14 pass, the next neural stage may use a bottleneck required to support the complete response and test decoded content, causal clamping, ablation and transfer to held readers. The exact factorized rule remains a sufficient implementation. This audit does not establish that a learner acquired the representation, and it does not test Level 9 self/other agency. Publish and verify source before execution, then archive and verify first results before replay.
