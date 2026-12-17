# HCWM 3.45E-L | Transfer falls short and a structured table succeeds

Ten of sixteen checks passed. The recurrent system always chose the right world action. Its reader forecast limited performance on new assignments. Five of sixteen seeds reached 90% joint accuracy on the held panel, below the required twelve. The same five-seed count passed the repair criterion. Both structured alternatives solved all held cases.

[Protocol](PLAN.md) · [Decisions](results/checks.csv) · [Means](results/summary.csv) · [Seed records](results/scores.csv) · [Verification](RUN_LOG.md)

| Panel | Neural joint | Repair agreement | Regret per decision | Fitted table | Reward table |
|---|---:|---:|---:|---:|---:|
| Familiar | 96.40% | 96.99% | .0186 | 100% | 100% |
| Held, all | 83.96% | 89.58% | .0681 | 100% | 100% |
| Held, never true | 84.09% | 86.11% | .0908 | 100% | 100% |
| Held, repeated outputs | 90.44% | 88.34% | .0679 | 100% | 100% |
| Held, bijections | 77.07% | 90.90% | .0682 | 100% | 100% |

## Causal tests and their limits

The query-blind mode achieved 40.23%, elimination 26.17%, flat lookup 27.73% and wrong-bank retrieval 25.07% on held queries. Changing the internal bank through the first hidden state produced 93.33% joint accuracy. Changing the external bank preserved the two predictions on 98.17% of trials. Erasing that state reduced reader accuracy to 23.10% with world accuracy still 100%. A structured predictor also solved 100% of the internal donor panel. Several interventions therefore discriminate between channels without distinguishing reflective thought from generic computation.

A token flip merely permutes the full crossed panel. Its accuracy duplicates the full-panel score, so those checks are dependent. Transformed assignments can also be familiar. The 16 training seeds share one held split. The reader program, stimulus decomposition and task heads are supplied. A table is given the two relevant addresses for each query, while the network has to learn to use them. The two tables show sufficiency under that prior. They do not establish that an unassisted table would discover the necessary inputs.

## Decision

Level 8 remains unresolved. E-M should randomize channel positions, infer the relevant pair from chosen-action consequences, and compare that discovery with supplied addressing and arbitrary pairs. Vary held assignments across seeds. Include the original unstructured recurrent system as a comparator and test the cost of using an incorrect pair. Keep the original E-L failures.
