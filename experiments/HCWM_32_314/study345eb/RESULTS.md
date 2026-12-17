# HCWM 3.45E-B | The monitor found the memory channels and failed to transfer

**8 passed, 8 failed, 0 inconclusive.** Across 32 seeds the input search always selected both memory channels. Mean neural accuracy on familiar combinations was 99.97%. It fell to 5.96% on the combinations excluded during training. A fitted first-order reward table solved both panels perfectly. Level 8 remains unresolved.

[Prospective design](PLAN.md) · [All decisions](results/gates.csv) · [Per-seed scores](results/scores.csv) · [Screening controls](results/selection.csv) · [Parameters](results/weights/) · [Replay and restart](RUN_LOG.md)

## What the percentages mean

Consider a world showing red, a memory containing green and a cue asking what reader B will do. The training split can include that world with that memory for reader A, and reader B with that memory in other worlds, while never combining all three. The held-out panel asks for those missing combinations. The categories are abstract symbols. Color names are illustrative.

All scores below are arithmetic means over seeds in percent. Each row sees the same 4,096 test scenes per seed. The overall reader column gives familiar cases three times the weight of held-out cases, matching the balanced full factorial panel. Reader accuracy refers to predicting the actual responses of the two frozen readers. Both readers implemented their assigned functions perfectly on all seeds.

| Policy | Familiar reader | Held-out reader | All reader | World | Tracks memory edit |
|---|---:|---:|---:|---:|---:|
| W only after continuation | 33.33 | 0.00 | 25.00 | 100.00 | 0.00 |
| W plus random pair | 35.47 | 0.29 | 26.67 | 99.90 | 2.25 |
| W plus discovered pair | **99.97** | **5.96** | **76.46** | 98.05 | 52.95 |
| W plus every channel | 100.00¹ | 4.75 | 76.19 | 97.55 | 52.37 |
| Fitted reward table | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| Copy one reader for both | 50.00 | 50.00 | 50.00 | 100.00 | 50.00 |
| Privileged arithmetic decoder | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |

¹ Rounded from 99.99898%. [Full summaries, including variation](results/summary.csv)

### Why the result matters

1. **Discovery worked in this circuit.** The search found the exact pair in 32/32 independent seeds, with no single-channel score reaching the threshold. It admitted nothing in either alignment-only or conditionally shuffled controls. The simultaneous interval for each 32/32 success rate is 81.72% to 100%. The same rankings arose from raw reward. The algebra in the protocol predicted that equivalence.
2. **Access helped within the training distribution.** The selected monitor gained 51.46 percentage points in overall reader accuracy over W alone. Even its best seed reached only 31.25% on held-out reader cases. A second recurrent learner given all channels struggled too.
3. **The interventions localize the behavioral failure.** Editing the world alone changed 47.02% of reader predictions even though neither reader depends on the world. Editing memory alone changed 3.91% of world answers. Rekeying without changing content altered 6.33% of answers. A nuisance edit changed none. The fitted table showed zero leakage or rekey sensitivity and tracked both interventions perfectly.
4. **The simple alternative learned.** The table estimated action payoffs from the attempted buttons and selected a source separately for each cue. It could pool evidence across worlds because its hypothesis class permits a reader to depend on just one pair. It had a useful structural bias. This was not a parameter-count-matched contest between the table and the networks.

A held-out accuracy below 25% can arise when the learner exploits the training distribution. Under each world and reader cue, one memory value is absent. An estimator that concentrates on the three seen answers can be systematically wrong on the fourth. The held-out subset is deliberately shifted. Its score alone does not measure the information available to an observer told the split rule.

## Decision by group

| Group | Pass | Failed IDs | Interpretation |
|---|---:|---|---|
| Discovery | 5/5 | — | Reliable channel selection |
| Use and transfer | 3/5 | 6, 7 | Inadequate overall and held-out accuracy |
| Interventions | 0/3 | 11, 12, 13 | Incomplete tracking and interference |
| Specificity | 0/3 | 14, 15, 16 | No registered advantage or distinctive residual signal |

The confidence procedure treats seeds as independent, with 16 simultaneous exact binomial intervals. Test 16 is a predicted algebraic control. Test 15 requires a five-point advantage over a comparator that reached the mathematical ceiling. Counting passes cannot quantify progress toward Level 8.

## Next causal question

Does mixing world and memory in a single predictor cause the transfer failure? A fresh-seed comparison can test whether selecting a source independently for each question rescues a neural learner. Keep the late cue, match training data and updates, and include unrestricted, randomly routed and ordinary reward-table controls. A positive result would identify a useful inductive bias. A credible stronger claim still requires excluding simple matched alternatives.
