# HCWM 3.45E-M | A simple reward learner discovers the connections

All 14 prespecified checks passed. This is a successful test of a competing explanation. A controller that searches pairs of channels and estimates action payoffs can show the earlier transfer and selective effects even when the operand positions are hidden.

[Design](PLAN.md) · [All checks](results/checks.csv) · [Seed results](results/scores.csv) · [Pair recovery](results/pairs.csv) · [Means and ranges](results/summary.csv) · [Reproduction](RUN_LOG.md)

## Results

Each of 16 fresh seeds had a separate reader split and channel permutation. All 64 query-specific pairs were recovered. The smallest seed-level validation gap was 0.1830 in squared prediction error. The selected rule reached 100% on held assignments, never-true contents, explicit edits and repair decisions. On the fixed reader, the world response is copied by construction. The information about the memory supplied by these tasks is sufficient for that rule.

| Predictor or manipulation | Mean held reader accuracy |
|---|---:|
| Discovered pair | 100.00% |
| Supplied pair | 100.00% |
| Unstructured recurrent network | 84.77% |
| Random pair | 20.37% |
| External pair trained against internal targets | 22.03% |
| Independently shuffled training and validation rewards | 24.79% |
| Selected rule after a silent change in connection | 25.13% |

The selected rule beat the recurrent network by at least five percentage points in 15 of 16 seeds. Seed 614 reached 96.33% with the recurrent network. The table has a two-input structural prior and extra validation trials. The recurrent network sees full training targets. This comparison is about whether a simple solution exists. It cannot establish which algorithm is more efficient with equal resources.

## Interpretation

The recovery result rules out a need to supply the exact channel addresses here. Prediction and repair can emerge from ordinary reward associations plus a small hypothesis class. Reversal measures reliance on the original dependency. The switch is unobservable by construction, so the drop by itself is no evidence of a specific deficit in self-monitoring. The task needs a situation where the learner has some evidence about the change.

Level 8 remains unresolved. The next question is whether an agent can anticipate changes in its own reader caused by a learning update before any new test feedback. Measure information contributed by the update, compare with a generic forward calculation and repeat with matched changes to an independent reader. Establish feasibility before interpreting any neural accuracy.
