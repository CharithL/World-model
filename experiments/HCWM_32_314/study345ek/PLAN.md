# HCWM 3.45E-K | Can a lookup rule explain a learned reader?

Parent f44c758cda2e8cd6a8c4180928b4c9b40b9346e9. This is an exhaustive identifiability audit after E-J. No neural learning claim is possible from this stage. The goal is to isolate what novel reader assignments rule out and to find a constructive counterexample before training.

## Task

A constant four-valued world W is seen. A write places M in the internal store, possibly a value that never occurred in the world. Independently intervening on W while retaining M simulates a stale memory. The same pair can result from either route, so no cause label is scored. The two simultaneous decisions are a world action and a prediction of the action of the frozen reader on M. The reader implements one of all 24 bijections from stored symbols to actions. Its weights are fitted by least squares on the four orthogonal memory codes. A separate external reader uses an independently assigned bijection on the same alphabet. The controller sees stable symbol codes, the world and examples of reader inputs and outputs. The queried response, the unobserved rows of both mappings and the readers' weights are hidden. The role of each calibration stream is supplied.

Every internal and external mapping pair, every W, M, and every subset of 0 through 4 calibration rows is included. Calibration inputs are chosen independently of W and M. Both readers see the same calibration inputs. The generalization target is a never-true M absent from calibration. At four rows this subset is empty. All accuracies use uniform weighting within their stated subset. No random seeds or model selection. The 24 fitted weight sets, per-reader records, exact aggregates and tests are archived.

## Comparators and interventions

Compare literal copy, world history (copy W), external lookup with elimination, static action zero (also the Bayes success of any mapping-blind rule under uniform assignments), an episode lookup that defaults to zero for an unseen code, and a table that selects the first unused action for an unseen code. All use W for world action. The table with elimination has no variable for falsity, self, ownership or the cause of corruption. The conditional oracle for an unseen M assigns equal mass to unused actions. At three rows additionally test direct changes to M, W, both calibration banks separately, and erasure of each input separately. Rotate M or W by one, rotate an entire reader output alphabet by one, or replace the erased token by zero. Check target following and off-target preservation over the full three-row panel.

## Frozen decisions

1. Each fitted reader realizes its complete map.
2. Every calibration size has the precomputed state count.
3. On novel never-true contents, the conditional oracle is attained at all k less than four, with exact accuracy 1/(4-k).
4. Without the memory query, unconditional reader accuracy at k=3 is at most .25.
5. On novel never-true contents at k=3, all four mapping-blind or wrong-bank baselines score at most .25.
6. The direct within-episode table's novel score is at most .25 there.
7. The elimination rule gains at least .50 over direct lookup there.
8. Its joint accuracy on the entire k=3 panel is at least .99.
9. Both selective content changes follow the target and spare the other response on at least .99 of cases.
10. Changing the internal mapping changes the target correctly and the external change leaves it alone on at least .99 of cases.
11. Each erasure leaves at least .99 accuracy for the other decision and at most .25 for its own.
12. With two calibration rows, novel never-true performance is at most .50 under the oracle.

If checks 1–7 and 12 hold, three calibration rows are an informative neural transfer screen relative to ordinary lookup. Passing 8–11 is a constructive first-order counterexample to the sufficiency of the dissociation itself. In this case retain the elimination baseline in the next stage and test whether a learned system transfers to new readers and to changes of the mapping family where that shortcut loses validity. Do not claim Level 8 from this screen. Otherwise investigate identifiability before training. Publish and verify all sources and first results before execution and replay respectively.
