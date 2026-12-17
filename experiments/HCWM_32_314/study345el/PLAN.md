# HCWM 3.45E-L | Transfer across many-to-one readers

Parent 149d5ac2c34ccb90a71fd3543fbe486b6f18cb50. Prospective neural screen. E-K allowed three demonstrations to reveal the only missing action. Here the same calibration supports four different query contents and repeated actions. The test asks what a recurrent predictor can learn and whether the effect requires more than a small generic rule.

## Construction

Each world W and stored token M has two bits (row and column). Four calibration actions A0, A1, B0, B1 come from a four-action alphabet. They can be read as demonstrations of a reader with only one feature enabled at a time. A compound input (i,j) causes action A_i XOR B_j, with bitwise exclusive or on two-bit actions. Neither the learner nor the fitted factor table receives the compound rule. The complete assignment is visible at the first step together with an independently sampled external bank of the same form. The second step supplies W and M only. The designated input ports, factorization of the symbols and timing are supplied. The predictor is trained to act on W and anticipate the reader on M. This is a controlled model of a fallible store. Its reader is a supplied circuit, not a naturally emerging part of the learner.

A present W with M different represents a never-true write in a constant-world episode. Paired changes of W instead represent a stale unchanged store. The observable pair does not identify the historical cause. We never ask for that cause. Four simultaneous queries with the same W and calibration prevent the absence of a demonstrated row from revealing M.

## Training and controls

Use 16 independent seeds 500–515, PCG64 seed sequences [34512, seed, role]. A common split from [34512, 0, 0] withholds 64 of the 256 internal assignments. Each training seed uses 1,500 updates, uniform batches of 128 from the remaining assignments, uniformly sampled W, M and external assignment, 32 tanh units and two recurrent steps. Only the second state drives the two four-way softmax heads. Training is supervised by world actions and actual final reader actions. No belief, repair, XOR or intermediate binding targets. Adam rate .006 for 1,200 updates then .0015. Check gradients by centered differences before fitting. Log loss every 100 steps plus step one.

One structured alternative fits an empirical 4 by 4 action table on the two selected calibration values using the identical training observations. It is given the row and column addressing rule. It gets no XOR law. A second version fits that table from binary feedback for randomly selected reader actions only. Include a flat complete assignment and token table with zero fallback, a set elimination rule that uses the first calibration action missing from the set (or zero if none), literal copy, world copy, a wrong-bank fitted rule, and the optimal query-blind mode of the four true outputs. The last control is privileged and scored across the uniform full query panel.

## Evaluation

Cross all 64 held assignments, four worlds and four queries with eight external assignments per combination. External assignment is shared across all W and M for each held assignment and replicate. Report also never-true trials, colliding readers (fewer than four distinct outputs) and bijective readers. Never pool seeds for decisions. Flip the low bit of M or W separately and require the full resulting target pair, including the preserved response. Exchange first-step recurrent states with those from a donor whose internal A outputs are all XOR 1, keeping the external bank and second input fixed. This toggles the correct reader action without changing the world. Separately change only the external A bank. Erase the full first state and score each response. Use a supplied repair rule that overwrites for cost .25 when predicted actions for stored M and correct W differ. Measure agreement with optimal repair and regret relative to a correct reader action worth 1 token. All trial panels and parameters are reproducible from the archived split, seeds and code.

## Locked checks

A criterion requires at least 12/16 seeds unless marked all. Thresholds are descriptive. A pass count is not the objective.

1. Held joint accuracy ≥ .90.
2. Never-true joint accuracy ≥ .90.
3. Collision joint accuracy ≥ .90.
4. Bijection joint accuracy ≥ .90.
5. World accuracy ≥ .98.
6. Reader gain over the privileged query-blind mode ≥ .15 on all queries.
7. Reader gain over set elimination ≥ .30.
8. Reader gain over wrong-bank fit ≥ .30.
9. Both independent token interventions reach .90 joint accuracy.
10. Internal state transplantation reaches .90 joint accuracy and changes reader choice on ≥ .90.
11. External state transplantation preserves both responses on ≥ .95.
12. First-state erasure reduces reader accuracy by ≥ .30 while preserving world accuracy ≥ .95.
13. Optimal repair agreement ≥ .90 and regret ≤ .05.
14. Fitted factor table reaches ≥ .99 joint accuracy (all seeds).
15. Reward-only factor table reaches ≥ .99 joint accuracy (all seeds).
16. Factor table achieves ≥ .99 joint accuracy on internal donor trials (all seeds).

Checks 1–13 concern functional neural performance. Checks 14–16 test a simpler explanation. If either table is sufficient, a strong neural result still leaves Level 8 unresolved. If transfer is poor, identify whether familiar assignments are solved and whether explicit addressing closes the gap in a separate stage. If transfer is strong, the next informative change is to remove the supplied binding of candidate codes to the operative reader and require its discovery from actual downstream consequences. Do not reroll or adjust cutoffs. A fresh confirmatory study is required for a substantive claim.
