# HCWM 3.45E-T | The location of the edit matters

**Memory could be changed much more accurately before the nonlinear transformation. Unrelated predictions still changed too often.** No method passed all four causal checks in any seed. Level 8 remains unresolved.

[Protocol](PLAN.md) · [All 31 decisions](results/checks.csv) · [Per seed](results/decisions.csv) · [By role](results/summary.csv) · [All interventions](results/interventions.csv) · [Inputs](results/inputs.csv) · [Reproduction](RUN_LOG.md) · [Next study proposal](NEXT.md)

## What was measured

We froze the same 16 E-S networks and evaluated all six roles in 16,384 held-out contexts per seed. The six roles were the world, stored memory and four entries of the reader that converts a stored symbol to an action. The seven answers were the world action, current reader action, four hypothetical actions after writing different symbols and the reader action after writing the true world. All E-S reference intervention metrics matched. The independent unit is the fitted seed. This is a follow-up on the same cases, not fresh confirmation.

For memory, we asked whether an edit made the network predict the correct new action when the true action should change. The table gives equal-seed means. Full accuracy includes every context. Stability is agreement with the previous prediction on all fields whose correct answer stayed the same, including collisions.

| Memory edit | Correct changed action | All seven correct | Unaffected answers stable | All predictions match a full input change |
|---|---:|---:|---:|---:|
| Original linear probe | 28.42% | 40.53% | 89.51% | 41.13% |
| Keep all other linear probe coordinates fixed | 36.88% | 48.79% | 94.06% | 49.29% |
| Three directions estimated from paired changes after tanh | 39.26% | 51.81% | 96.10% | 52.55% |
| Three directions estimated before tanh | 97.89% | 96.77% | 97.17% | 100% |
| Mean change after tanh, no donor | 36.47% | 49.71% | 95.68% | 50.39% |
| Mean change before tanh, no donor | 97.89% | 96.77% | 97.17% | 100% |

The first four edits use the state obtained after the requested change as a donor. The final two read the initial class with an analyst-fitted probe and apply a +1 shift estimated from training contrasts. They receive the requested role and operation. The classifier, contrast labels, intervention rule and access to internal activations are supplied by the experimenter.

## Which explanation survived?

**Overlap contributes to the difficulty but removing it did not solve the task.** The dual projection held all other probe coordinates fixed to numerical precision while changing memory. Mean primary accuracy increased 8.46 percentage points. No seed achieved the joint improvement, accuracy and preservation thresholds. The other probe scores can remain fixed even when other behavioral outputs change.

**A better linear direction helped only partially.** The paired post-tanh projector captured an average 84.16% of the squared memory displacement, compared with 63.11% for the original span. Only 10/16 seeds achieved the specified 20-point increase, below 12. The mean change in primary accuracy was +10.84 percentage points. Neither post-tanh alternative passed memory rescue.

**The coordinate check behaved as expected.** Before tanh the layer computes a sum of input contributions plus a bias. For any one four-valued role its differences span at most three directions. A correct rank-three projection in this space should recover the full changed state. All 16 seeds reproduced all donor predictions, with maximum relative residual below 2 × 10⁻¹⁵ across roles. This reproduces the predictor's errors as well. The nonlinear transformation makes the same displacement depend on the original context. The result cautions against treating failure of a linear post-tanh edit as proof that memory was absent or intrinsically inseparable.

**No donor was needed for this particular fixed operation.** Fit-only shifts before tanh passed in 16/16 seeds with worst observed agreement of 99.73% and worst changed primary accuracy of 96.52% across all roles and seeds. The post-tanh shifts passed in 0/16. This establishes what an external experimenter can do with calibrated access to the hidden layer and a role-specific instruction. The frozen learner never autonomously selected these operations.

## Complete decision counts

Each entry counts seeds meeting the prescribed worst-role criteria. Twelve of 16 were required. The full gate carries forward E-S 1–8.

| Method | Transfer | Advantage over random | Necessity | Ablation exclusivity | All four | All twelve |
|---|---:|---:|---:|---:|---:|---:|
| Original probe | 0 | 0 | 0 | 8 | 0 | 0 |
| Dual | 0 | 4 | 0 | 10 | 0 | 0 |
| Paired post-tanh | 0 | 3 | 0 | 6 | 0 | 0 |
| Preactivation | 0 | 16 | 16 | 15 | 0 | 0 |

| Other prospective question | Seeds | Reached 12? |
|---|---:|:---|
| Dual memory rescue | 0 | No |
| Paired memory rescue | 0 | No |
| Paired memory energy improvement ≥ .20 | 10 | No |
| Preactivation coordinate check | 16 | Yes |
| Donor-free post-tanh transfer | 0 | No |
| Donor-free preactivation transfer | 16 | Yes |
| Exact input fails preservation | 16 | Yes, a negative finding |

Full, changed-field and primary accuracy cleared the transfer thresholds for every preactivation role and seed. Preservation missed .98 in 84 of 96 seed–role pairs, including at least one role in every seed. A method that reproduces the complete donor predictions exactly inherits this issue. Results for a different predictor could differ. A rank-matched random edit does not control for displacement size.

## What a stability failure means

The partition below counts full-input interventions over 16 × 6 × 16,384 = 1,572,864 paired comparisons. Each comparison examines the set of unchanged target fields as a whole. Comparisons overlap and are not independent samples.

| Among 55,135 unstable comparisons | Count | Share |
|---|---:|---:|
| All protected answers originally correct, then one or more wrong | 23,113 | 41.92% |
| At least one protected error originally, then all correct | 30,338 | 55.02% |
| Errors before and after, different predicted answers | 1,684 | 3.05% |

The original gate counts corrections and regressions equally. Neither should be discarded when testing invariance. The 23,113 regressions establish that instability includes genuine damage. Descriptively, even counting only regressions as a fraction of all interventions, 9/16 seeds had at least one role exceeding 2%. This supplementary calculation does not replace the registered criterion.

## Limits

The exact linear reward alternative in E-S remains sufficient. This analysis tests coordinate-dependent causal interventions on the predictor. The predictor still has no control over its own live reader. Direct access to reader matrices, analyst-specified roles, four fixed symbols, repeated contexts and the restricted +1 operation limit generalization. E-T does not establish reflective self-modelling.
