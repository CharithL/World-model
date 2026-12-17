# HCWM 3.45E-R | Counterfactual reader prediction requires the full relation

All fourteen checks passed across all 9,216 combinations of world, memory, operative reader and external reader. The first run and replay reproduced all outputs and the log byte for byte. This is a representational feasibility result. No learner was trained.

[Protocol](PLAN.md) · [Checks](results/checks.csv) · [States](results/states.csv) · [Interventions](results/interventions.csv) · [Replay](RUN_LOG.md)

## Minimal state result

The complete required response contains a world action, current reader prediction, four counterfactual reader predictions, falsity judgment and repair decision. It induces exactly 384 behavioral equivalence classes, one for every world, memory and operative-reader triple. Removing the counterfactual panel collapses the requirement to 32 classes.

Hiding world, memory or the operative reader gives an exact 25% ceiling on the corresponding four-way output. A one-bit false flag cannot replace memory identity and also yields a 25% current-reader ceiling. A direct table defaulting to action zero on held reader permutations achieves 25% on current, counterfactual and repair decisions. The factorized W, M and reader rule is exact.

Never-true memories constitute 75% of states. This proportion is fixed by independent uniform W and M, not a performance estimate.

## Causal structure

| Intervention | Required fields preserved | Intended reader or world output changed |
|---|---:|---:|
| Memory rotation | 100% | 100% |
| World rotation | 100% | 100% |
| Operative-reader rotation | 100% | 100% |
| External-reader rotation | 100% | 0% |

Changing memory preserves world action and the complete reader map while changing the current reader prediction. Changing world preserves all reader outputs. Rotating the operative reader changes all five reader-action outputs while preserving world and falsity. The matched external reader is causally irrelevant. These are properties of the frozen structural task.

## Scientific decision

E-R supplies a stronger target than a single false-memory query. Any successful bottleneck must support current and counterfactual content, world action and reader mapping simultaneously. The result excludes one-content and false-flag-only summaries. It does not exclude a factorized first-order implementation, which is the exact solution. It also does not show that a learner acquired or causally used such a state.

E-S should train fresh bottlenecked networks on partial reader panels and held world-memory-reader combinations. Prospectively test full-panel transfer, never-true contents, decoder independence, state transplantation, selective ablation and repair. Compare with the exact factorized rule, direct lookup, one-content, false-flag-only, reward-only and matched external models. Success would be evidence for learned functional Level 8, still separate from Level 9 self/other agency. A second fresh confirmation with frozen thresholds would remain necessary.
