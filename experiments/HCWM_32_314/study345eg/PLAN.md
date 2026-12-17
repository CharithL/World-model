# HCWM 3.45E-G | Learning when to probe which representation

**Prospective neural protocol** · Parent `e039155c640243d52cfd9402a07e09c82f42b675` · seeds 300–331 · [Reproduction](README.md)

## Question and limits

[E-F](../study345ef/RESULTS.md) proved that passive observations cannot identify which of two matched representations controls a downstream reader, while a supplied perturbation can. E-G asks whether a two-stage action-value learner can acquire a contingent probe-and-repair policy from the realized outcomes of the probes and final actions it selected, transfer to withheld combinations, and respond correctly when the operative connection flips.

The intervention actions, restoration, change bit, content variables, repair actions, reward and temporal boundary are supplied. The learner does not discover that these variables belong to itself. A generic causal rule and a small equality table are expected to solve the task. Passing the learning criteria can establish causal source tracking within this architecture, not Level 8.

## Environment

W, X and Y are four-valued. A hidden fair bit C selects X or Y as the operative memory. X and Y are otherwise statistically identical. Cost c is 1/4 or 3/4 token. Probe price p is one of 0, 1/64, 1/32, 1/16, 1/8, 1/4 or 1/2 token.

The first action is no probe, probe X or probe Y. A probe temporarily changes its target, reports one when the downstream reader changes and zero otherwise, then restores the source. No probe returns a separate null symbol. The second action is keep, overwrite X with W or overwrite Y with W. Reward is one when the operative source equals W after repair, less write and probe costs.

The initial network receives seed-specific independent permutations of the one-hot codes for W, X and Y, three supplied equality flags, c and p. After the probe, the second network additionally receives the selected probe and its one-bit or null result. C is never an input. Every evaluation state is paired across C=0 and C=1.

## Training from selected outcomes

Enumerate exploratory episodes over W, X, Y, c, p, C, selected probe and selected final action. Each episode returns one probe result and one realized reward. The learner never receives the other source identity, other probe results or unselected final-action rewards.

Q2 fits the value of the selected final action by squared error. Q1 uses fitted Q iteration. For the selected probe, its target is the maximum predicted Q2 value after the observed transition, less probe cost. Thus the learner is supplied ordinary action maximization and bootstrapping. It is not supplied the true counterfactual reward.

Both networks have two tanh layers of width 48 and three linear action values. Train each for 3,600 float32 Adam steps, batch 256, betas 0.9 and 0.999, epsilon 1e-8. Learning rate is 0.006 for 80% and 0.0015 thereafter. Seeds 300–331 independently set input permutations, initialization and minibatches. No early stopping, rerolls, seed replacement or tuning on evaluation.

For each seed withhold every visible state satisfying

    (W + 2X + Y + index(c) + index(p) + seed) mod 4 = 0.

All selected probe and repair trajectories for those states are absent. This reserves one quarter of visible combinations while retaining every component, equality pattern, cost, price, signal and action in training.

## Controls

| Policy | Information or rule |
|---|---|
| active | Learned Q1 probe and learned Q2 repair |
| passive | Learned Q2 with no probe and null signal |
| inverted | Active Q1, with the learned change bit reversed before Q2 |
| neutral | Active Q1, with the probe result replaced by null |
| flat_table | Direct state table, with a no-equality pooled fallback for withheld states |
| equality_table | Same table, with supplied equality-pattern fallback |
| content | Fixed content-only E-F rule |
| always_probe | Probe X and apply the exact source-specific repair |
| generic | Exact E-F value-of-information and one-bit causal rule |

The generic and equality controls are deliberately strong first-order alternatives. The table is given the same exploratory records. The generic rule receives the true task equations and is an upper bound. Equality flags favor all learners and make relational transfer easier. Inverting or nulling the bit is a distribution shift for Q2 and tests causal dependence without identifying a unique mechanism.

## Evaluation

Score all 896 visible states under both hidden sources. The first action is chosen before C. Average realized reward across the paired sources and compare it with the exact E-F optimum for that visible state. Report all-state and held-out reward, regret, exact-optimal fraction, probe frequency, probe frequencies at prices 1/16, 1/8 and 1/2, and final-action accuracy under paired source flips.

The source-flip measure asks whether the same policy selects the correct final action after the probe bit changes under C=0 versus C=1. It is an immediate paired intervention, not a temporally persistent regime change.

## Locked criteria

Use 20 two-sided Clopper–Pearson intervals over 32 seeds with Bonferroni tail 0.05/40. Pass if the lower bound exceeds 0.70, fail if the upper bound is below 0.70, otherwise mark inconclusive.

1. Active regret ≤0.03 token.
2. Active held-out regret ≤0.04.
3–4. Active exact-optimal fraction ≥0.85 overall and ≥0.80 held out.
5–6. Reward gain ≥0.15 over passive and content-only controls.
7. Held-out reward gain ≥0.10 over flat table.
8–9. Inverting and nulling the probe result each reduce reward by at least 0.15.
10. Probe rate at price 1/2 ≤0.05.
11. Probe rate at price 1/8 is within 0.10 of 9/16.
12. Probe rate at price 1/16 is within 0.10 of 15/16.
13. Source-flip final accuracy ≥0.90.
14. Generic causal rule has zero regret.
15. Active regret is within 0.03 of the equality table.
16. Active reward exceeds the equality table by at least 0.05.
17. Active reward exceeds always probing by at least 0.02.
18. Active reward exceeds the generic rule by at least 0.05.
19. Equality table has positive regret.
20. Generic one-bit rule has positive regret.

Require 1–13 for the narrow acquired causal-policy claim. Criteria 14–20 test stronger explanations. Criteria 16 and 18–20 are expected to fail if simple causal structure suffices. A pass count is not a scale of metacognition. Even all acquisition passes would remain exploratory and would require fresh confirmation after any design review.

Publish and verify sources before execution. Archive and verify all parameters, failures and scores before replay. Preserve the first run unchanged.
