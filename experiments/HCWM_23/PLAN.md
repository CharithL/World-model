# HCWM 2.3 | When should a recurrent predictor add a signal?

Protocol fixed before execution on 15 December 2026. Parent [HCWM 2.2A](../HCWM_22A/README.md), commit 42db385f2dba2a7d11186467ab43a5d288953091. Publish the code, protocol and input hashes to GitHub and verify them before compilation or training. Do the same for corrections and record failed attempts. Preserve negative results.

## Research question

Can prediction errors guide the choice between recombining available observations and adding a missing observation? Does a chosen change improve held-out prediction, identification of changing faults and survival? Does the learner actually use the new information?

Three ideas are adapted for this experiment. [C1/C2](https://github.com/CharithL/C1_C2-Model/blob/ffe2e0f505d81e5f3baa98486bd3d7a070bd66db/C1_C2_MINIMAL_TEST_GUIDE.md) suggests inspecting unexplained errors. [Explorer](https://github.com/CharithL/Explorer-agent_V3/blob/1f09bc35fe03df1d97582d3ca9b3e99a834d1982/diagnostics/intervention_protocol.py) tries a change within the current vocabulary first. [DESCARTES](https://github.com/CharithL/Descartes_universality/blob/837d3e28b2eb23f5df20b3b4aaafb544f968a63d/human_wm/ablation/resample_ablation.py) compares probing with targeted and random interventions. We implement these ideas directly here. No LLM, imported agents, fitness search or evolution.

## Controlled task

Use the unchanged 2.2 switching simulator, costs, remedies, background flip, and 96-step survival cap. Retain the raw delay for reference arms. For the discovery task only, replace its direct presentation with four-valued sensors. A and B are in the initial vocabulary. Eight anonymous candidates can be inspected by the diagnostic, but cannot enter the policy until selected. A ninth independent stream supplies an equal-size sham. A common world, common actions, and common randomness underlie all encodings.

| World | How delay D is observed | Correct deployment |
|---|---|---|
| known | D = (A+B) mod 4 | Recombine A and B. Reject additions. |
| missing | D = X, one of eight candidates | Find and admit X. |
| joint | D = (A+X) mod 4 | Find and admit X despite its zero marginal association with D. |
| null | D is hidden and independent of all sensors | Reject additions. Outcomes and remedy responses can still help. |

Implement by sampling D in the simulator and inverting the relations above. All other sensors are uniform and independent. These codes are concealed from fitting and screening. Identity is balanced twice per position in each panel. Matched partners share distractors. The representation change is engineered access to a signal in a finite bank, not the invention of a sensor. The changed observation interface makes this a diagnostic extension of 2.2. No transfer of old genomes is claimed.

## Architecture, training and separation

- Use a new 16-unit tanh recurrent predictor. Its state starts at zero. Before the outcome, an affine sigmoid readout for the current sensory key and proposed action predicts the probability of a mistake. After feedback, update the state with a shared recurrent matrix and an embedding indexed by key, actual action and actual error. Predictive fitting uses binary log loss on observed actions. It never receives state labels, counterfactual outcomes, the delay mapping or a simulator-derived teacher policy.
- C2 first fits an A-only coarse predictor (4 keys), then allows all A,B combinations (16 keys). The C1 candidate adds one four-valued stream (64 keys). A separate predictor adds the ninth irrelevant stream (64 keys). Everything else is held fixed, including the training stream and update budget. These are refits from matched starts. Identical fits are reused within seed. Distinct models can have different numbers of embedding/readout parameters.
- Two capacity references see raw D. One learns the same outcome objective. The other is supervised with current pre-action fault labels and has a three-way softmax from the recurrent state. The latter has no action policy. Both can use past actions, delays and outcomes. Neither is the original evolutionary network. Labels are otherwise restricted to scoring and the independent post-training unit audit.
- Each fit gets 320 batches of 128 independent 24-step scenes with random actions (accept 1/2, each remedy 1/4). Use full backpropagation through these histories and Adam, learning rate .012 for 240 steps then .004 for 80. No early stopping. Observe the full scene during fitting and forced probes. In live play stop counting at depletion.
- Seeds 0–15 are the first panel, 16–31 an independent confirmation sample. Both are run with the same published code and no intermediate tuning. Base stream 23000000 + 1000 × seed. Offsets 0/1 fit, 10 screen, 20/21 validation, 30/31 predictive test, 40 rank, 50 switching, 60 legacy, 70 matched, 80 play. Offsets 101, 103, 104 and 105 provide sensor noise, initialization, interventions and shuffle. The two panels check sampling variation within this design.

## Decision before tests

1. Freeze the C2 model. Use 8,192 new 13-step all-accept histories. On the final step compute signed residual = observed error indicator minus predicted error probability. Keep just one residual per independent history. No labels enter.
2. For each candidate, estimate the mean residual within each A,B,candidate cell on the first 4,096 histories (sum divided by count + 8). Center over its four candidate values within A,B. On the other 4,096 histories score the product of this contrast and the observed residual by its mean divided by its standard error. Choose the highest of eight. Require score > 3.5. This is a screening heuristic, not a calibrated significance claim. Compare top choices to unconditioned binary error association and the same conditional calculation on raw error counts. Report ties via first maximum.
3. Fit the candidate and sham even on rejection for auditing. An independent set of 2,048 random-action scenes must favor the candidate over C2 by more than both .001 nats per step and three paired episode standard errors. Require both screen and validation for expansion. Otherwise retain C2. Freeze deployment before opening test metrics. Apply the same rule everywhere. Do not select by the known channel index, future survival or probe labels.

## Independent tests and ablations

- Predictive test uses 2,048 fresh random-action scenes. Average loss within episode. Test discrimination after 12 forced accepts, query at D=3. Use 4,096 switching histories including healthy cases. Score the two faults equally, excluding healthy, as correct minus opposite remedy on a two-way forced classification. Outcome models choose the lower-risk remedy. Supervised and Bayesian classifiers choose the more probable fault. Report fractions in CSVs, multiply by 100 for net points. Also report the single-delay and short-delay shortcuts.
- Use 2,048 original synthetic pairs for comparison only, plus 2,048 new pairs generated by the 2.2A matched protocol. Delay counts, all short events, the last event and every error position agree in each matched pair. Include the strong high-delay count comparison. Shuffle delay positions independently within histories for a null. Require exact zero on matched histories invisible to the relevant inputs, and check a wiped state separately.
- Play 1,024 fresh unforced lives per seed and scale, starting with zero state. The learned policy maximizes immediate payoff from its risk estimates. Count active steps and healthy remedy rates. Evaluate at ordinary strength and at 75% strength without refitting. Verify all lifespans for Bayes, cycle and always accept directly against the original C++ routine on the same random draws.
- On the candidate model, replace the selected channel by fresh independent values **only when writing memory**, leaving the decision input intact. Compare with replacing B using the same values. B is irrelevant in missing and joint. For live play this can change future actions. For switching, history actions and errors remain fixed.
- Rank units on 4,096 independent switching histories by absolute correlation with current fault among fault cases. Fit a centered linear ridge probe (penalty 1) and compare with an untrained copy. On held-out switching histories replace the four highest-ranked activations with values from a different history matched for last delay and outcome. Use the same donor for four uniformly sampled units, repeating both interventions 16 times. Measure drop in net points. This tests disproportionate reliance on units, with possible off-distribution combinations. It cannot prove uniqueness or a self-model.

## Criteria fixed before running

Use 20,000 paired percentile bootstrap resamples over the 16 seed-level means per panel, 95% intervals. Use the same bootstrap draws across contrasts. Require each claim to pass in both panels. Bounds are nominal and describe simulator variation. No omnibus biological inference or family-wide error control is intended.

| Claim | Criterion in each panel |
|---|---|
| Supervised capacity | Lower bound of switching advantage over the delay-0 shortcut > 0. |
| Recombination and restraint | Known coarse-to-core loss improvement lower bound > .001 nats. At most 1 of 16 unnecessary expansions in each of known and null. |
| Correct expansion, separately in missing and joint | At least 14/16 deploy the correct candidate. Lower bounds on test loss gains over both core and sham > .001 nats. |
| Behavioral transfer in each expansion world | Positive lower bounds on deployed minus core switching net, matched net and normal lifespan. |
| Historical signal use in each expansion world | Positive lower bound on switching net after B replacement minus net after selected-stream replacement. |
| Internal localization in each expansion world | Positive lower bounds for trained minus untrained decoding and targeted minus random damage. |
| Negative control in every world | Deployed shuffled interval entirely inside ±3 net points. |

Report failures individually. Comparisons against cheap selection rules, full-information baselines, weakened faults and the synthetic test are descriptive. Even success on all criteria would leave autonomous invention, continual reorganization and evolutionary accessibility open.

## Reproduction

Linux, g++ 14 with C++17, Python 3.12, NumPy 2.3.5 and pandas 2.2.3. From experiments/HCWM_23 in a checkout that includes 2.2 and 2.2A, use `JOBS=4 bash run.sh replay` with a fresh destination. Check `(cd replay && sha256sum -c ../results/outputs.sha256)` after publication. All gradients receive a finite-difference check before fitting. Save all routing scores, all seed metrics, hashes and loss traces, deployed and reference weights, summary intervals and pass/fail decisions. Refit to recreate other models. Keep the registered protocol unchanged.
