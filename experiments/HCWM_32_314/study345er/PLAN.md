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
