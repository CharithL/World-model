# HCWM 3.45E-O | Does a learned predictor anticipate interference?

Parent 73137ad54dfcb9b062af56fe6f42621d700680d7. E-N established a value gap from local scores and a generic linear explanation. Here a neural learner sees the pre-update score vectors for the queried item and training item, the one-hot training target and learning rate. It never sees the updated reader at test time. This tests the acquisition of a prospective prediction, with world, query and local access already supplied.

## Protocol

Use the exact E-N linear update and the primary panel in which M, W and U are distinct. In each independent seed 700–715, shuffle all 24 initial reader permutations and hold six out. Hold out four full profiles by choosing two complementary pairs among the 16 binary margin profiles. No held permutation or held profile appears in fitting. NumPy PCG64 [34515, seed, role], role 0 split, 1 initialization, 2 training. Train a single 13-input, 24-tanh-unit softmax network per seed with 1,200 Adam steps on 128 examples each. Rates .15, .30 and .45 are balanced in expectation. Inputs are uniformly sampled training permutations, profiles, ordered distinct training and query items, and targets. Predict the observed post-update action; no update formula or changed-case indicator is given to the network. Use rate .008 for 900 steps then .002. Validate derivatives first.

Exhaustively evaluate every test permutation crossed with every test profile, ordered distinct M/W/U, training target and rate. Also evaluate familiar assignments on the first six training permutations and the first four training profiles. Test two new rates, .23 and .40, separately. Never reselect seeds. Report prediction on genuinely changed actions and stable actions separately. Compute the public majority accuracy over held profiles conditional on the public variables. E-N's overall 79.17% does not substitute for this split-specific ceiling. Swap only the queried margin and re-evaluate, preserving the pre-update winning label. Evaluate the other item W with identical weights, compare predicted M and W actions to choose whether to repair at cost .25, and score agreement and regret against a reader that is actually updated. A world action copies W. This is not trained.

## Alternatives

A fitted first-order controller knows the rate, the query and training margins and whether the training target equals either pre-update winning label. It chooses to repeat the old query action or use the training target. On the same training examples as the network it gets only correctness of a uniformly selected one of those two actions. It estimates the better action in each cell, with ties favoring repeat and nearest trained rate for the two new rates. This comparison supplies a reduced action set and explicit equality features. The exact forward rule uses E-N's input overlap, which is one on the distinct-item panel. Independently swap external margins by enumerating all 16 profiles for each held test case, keep labels fixed, and measure how well this relabeled neural predictor forecasts the original internal outcome. Record unchanged-label accuracy and direct target copying.

## Frozen decisions

At least 12 of 16 seeds unless all required. Checks 1–8 concern the held reader and held profile panel at training rates.

1. Neural accuracy ≥ .95.
2. Accuracy on changed actions ≥ .90.
3. Accuracy on stable actions ≥ .95.
4. Gain over public majority ≥ .12.
5. Gain over matched independent margins ≥ .12.
6. Queried-margin flip prediction accuracy ≥ .95 with other-item actual action unchanged in every case.
7. Repair agreement ≥ .95 and regret ≤ .025.
8. Both small-table prediction and repair agreement ≥ .99 across all seeds.
9. Neural accuracy ≥ .90 and changed accuracy ≥ .80 at each new rate.
10. Neural repair regret ≤ .04 at each new rate.
11. Forward-rule accuracy is 100% on every panel for every seed.
12. For at least 12 seeds the smaller reward controller is within .01 of or exceeds neural prediction accuracy at the trained rates.

If 1–7 pass, report learned local transfer. If 8 and 12 pass, a simpler fitted strategy also suffices on that panel. A failure on the new rate panel must be retained and diagnosed, even if the primary screen succeeds. No claim of Level 8 follows from this task alone. The prediction can be solved by generic score arithmetic and the task supplies access to the two relevant vectors. Use findings to decide whether to investigate continuous update variation or remove supplied selection of evidence. Verify the full source before execution, then the archived results before replay.
