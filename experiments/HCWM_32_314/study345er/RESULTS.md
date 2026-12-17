# HCWM 3.45E-R | Corrected false-flag ceiling

**13 of the 14 original criteria hold.** Original check 5 fails. The earlier claim of 14 passes is withdrawn because checks 3 through 6 were unconditional and the reported ceilings were constants. The corrected audit computes every ceiling from all 9,216 cases. All 14 mathematical checks in the post hoc amendment agree with the enumeration. The failed original criterion remains recorded. Level 8 remains unresolved.

[Original archive](https://github.com/CharithL/World-model/tree/df86146ba2144fd4d8e041a1cb5698f186a6a8b8/experiments/HCWM_32_314/study345er) · [Protocol and amendment](PLAN.md) · [Original scoring](results/original_criteria.csv) · [Amended scoring](results/checks.csv) · [Counts](results/ceilings.csv) · [Replay](RUN_LOG.md)

## What the observer can infer

| Information withheld or replaced | Predicted value | Optimal correct | Accuracy |
|---|---|---:|---:|
| World hidden | World action | 2,304/9,216 | 25% |
| Memory hidden | Current reader action | 2,304/9,216 | 25% |
| Memory replaced by its false flag, world and maps visible | Current reader action | 4,608/9,216 | 50% |
| Operative reader hidden | Each of the four counterfactual actions separately | 2,304/9,216 each | 25% each |
| Operative reader hidden | Entire panel correct | 384/9,216 | 1/24 |
| Only the flag visible, with world and maps removed too | Current reader action | 2,304/9,216 | 25% |

When the flag says true the memory equals the visible world. The observer predicts all 2,304 such cases correctly. When false there are three equally probable alternatives, yielding 2,304 correct among 6,912. The sum is 4,608. Hiding the world and the maps too would answer a different question.

## What survives

The [state enumeration](results/states.csv) is byte-identical to v1. Requiring the panel still induces 384 distinct responses, compared with 32 without it. The direct table defaults to zero on the six held maps. Across 2,304 held states, current, per-coordinate and repair accuracy each equal 25%. On 1,728 false held states current accuracy is 25% and repair accuracy is 0%. The exact factorized rule succeeds throughout. See the [summary](results/summary.csv).

The [interventions](results/interventions.csv) preserve every designated field and change every targeted field. Rotating all four external outputs in all 9,216 cases leaves every task response unchanged because this input is disconnected by design. The observed selectivity is a property of the task. No network was trained. Under a bijection rewriting a false memory always changes the action, so the false flag alone suffices for the binary repair judgment. The 75% mismatch fraction is fixed by the design. A constant world permits a never-true interpretation, but no temporal trajectory here distinguishes stale from never-true contents.

## Next decision

The original gate failed. The amended audit supports a new exploratory study under the explicit continuation request. It supplies no prospective confirmation of the original claim.

The next unused stage is exploratory E-S. Compare a learned bottleneck with equal-information first-order, copy, tabular, reward-based and recurrent controls and a matched external map. Use a learner's operative reader. Hold out world–memory–reader combinations and partial panels, and include both stale and never-true memories. Require independent world action and forecasts, transfer across queries, targeted state transplantation, selective ablation, directionality and exclusivity. Score the false-flag strategy on the actual split. The 50% bound applies to E-R's uniform design. Break the coincidence between repair and falsity with some many-to-one readers or measure the specific action after repair. Inspect surviving factorized solutions and any equivalent relabeling. Publish exact thresholds and fresh seeds before any training. A qualifying study still needs separate fresh confirmation with unchanged criteria and controls.

Functional Level 8, self/other agency at Level 9 and consciousness are distinct questions. E-R establishes none of them.
