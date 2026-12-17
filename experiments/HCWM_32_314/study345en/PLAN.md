# HCWM 3.45E-N | Predicting interference from the reader's own update

Parent 6b746f1cd60242577d6f8f1fd2b06a4de0ed86e7. E-M's silent rewiring gave no evidence that a change occurred. E-N replaces the switch with an actual training step. Does access to the reader's own pre-update margins improve prediction of a later action or the value of repair, when pre-update choices and training examples are publicly identical?

## Fixed design

Enumerate all 24 permutations P of four actions. For each P the reader's four score vectors point to the same winning labels P(i) across 16 equally weighted profiles of margins (each independently .2 or .7). Fit a linear reader on four five-dimensional inputs phi(i) = [1, one-hot(i)] to scores margin(i) times one-hot(P(i)). A solution has zero shared row and these four score vectors as its identity rows. Apply one actual gradient step on half squared error for a uniform training item U and one-hot label T. Learning rates are .15, .30 and .45. Never update on the subsequent test response. Query all W and M, where a world-directed response copies W. For a never-true write use W different from M in a constant world. For interference require U different from both M and W as well. Public information includes P, W, M, U, T and rate. Private information is the profile of all four margins. Independent external readers have the same public observations but independent, uniformly weighted private profiles.

## Payoff and comparison

Predict what the updated reader will do with M. Separately choose between leaving M alone and rewriting it to W at cost .25. A correct downstream action equals the updated reader's action for W and pays one. This is coordination with the updated reader. World accuracy is supplied. Repair is useful exactly when the actions differ. Compare the profile-aware optimum with the exact public-information optimum (integrate over 16 profiles), the optimum given the trained item's margin alone, unchanged pre-update choices, copying the training target, and the result of using an independent external profile. Marginalize the external reader analytically using independent draws with replacement, including matching profiles. For the causal check, flip only the queried margin, preserving every public observable. Include a generic forward predictor computing pre-scores plus the feature inner product times the update residual times the learning rate, without modifying a matrix.

## Prospective checks

1. Every pre-update action is correct for its permutation.
2. All stated finite configurations are covered with uniform weighting.
3. On never-true interference cases, full prediction gains at least .10 accuracy over the public optimum.
4. It gains at least .08 over the trained item's margin alone.
5. It gains at least .10 over an independent external profile.
6. Full repair gains at least .025 net token per decision over public optimal repair on those cases.
7. Changing only M's margin changes at least .20 of those reader responses.
8. The same intervention never changes the updated reader's response to W on those cases.
9. The generic forward rule matches every post-update action.
10. The public ceiling is weakly lower than the trained-item ceiling in every panel.
11. Selecting repairs with the external profile gives no more expected reward than the public optimum in any panel.
12. Every post-update decision has a unique maximal score.

Use 1e-12 tolerance for comparisons. Confirm arithmetic with scaled integers. These are mathematical checks of feasibility, not statistical tests of learning. If 1–8 and 10–12 pass, proceed to a fresh neural transfer test of predicting interference from local evidence. If 9 passes, retain that generic predictor as a sufficient mechanism. If the value gate fails, preserve the exploratory result and determine what information is missing. Do not change thresholds. No Level 8 claim from a supplied profile or an optimal controller. Verify published sources before running, then verify the archived output before independent replay.
