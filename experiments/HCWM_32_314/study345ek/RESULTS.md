# HCWM 3.45E-K | A table reproduces the double dissociation

**All 12 audit checks passed.** This counts against treating a selective response as evidence sufficient for Level 8. It is a constructive demonstration about the task. It does not show that a neural learner uses this particular strategy.

[Protocol](PLAN.md) · [All checks](results/checks.csv) · [Panels](results/panels.csv) · [Per-reader records](results/by_reader.csv) · [Replay](RUN_LOG.md)

## Why a small table works

There are four possible stored symbols. A fitted reader maps them to four distinct actions. If three input-output pairs have been observed, only one action is unused. Fill that action into the last row, copy the current world for the first decision and retrieve the stored symbol's row for the second. Nothing in that procedure evaluates whether the memory is true.

| Calibration examples | Novel never-true states | Lookup with zero default | Table with elimination | Conditional upper bound |
|---:|---:|---:|---:|---:|
| 0 | 6,912 | 25% | 25% | 25% |
| 1 | 20,736 | 25% | 33.33% | 33.33% |
| 2 | 20,736 | 25% | 50% | 50% |
| 3 | 6,912 | 25% | 100% | 100% |

Conditionally on k rows, all permutations of the remaining actions are equally likely. Each unseen row has 4−k possible outputs, giving the bound 1/(4−k). All 147,456 configurations were enumerated, including full calibration. They are finite states, not independent training replications.

## What the interventions establish

Across all 36,864 three-row configurations the table solved both decisions. Changing world or memory changed the correct response while preserving the other on every case. Changing the designated reader shifted its prediction correctly. Changing the independent external reader preserved it. Replacing either input with zero left 25% accuracy on its own decision and 100% on the other. This uses a supplied bank designation. Ignoring the other bank is easy. The erasure statement applies to the entire panel. Restricting to unseen rows alone reveals which row is missing and can conceal a shortcut that ignores memory.

## Decision

A static lookup is inadequate, but a table with elimination suffices. A novel test should vary reader structure so that multiple actions can coincide and the unseen target is inferable from evidence other than a missing action. Measure both query dependence and transfer to independent readers. Keep a generic compositional predictor alongside lookup. Neither the perfect table nor the separate reader fits support a Level 8 claim.
