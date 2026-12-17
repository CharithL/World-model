# HCWM 3.45E-S | Can a joint neural state support selective edits?

**Exploratory mechanism study, prospective criteria.** Parent [corrected E-R](https://github.com/CharithL/World-model/commit/a273e22f760f0a5ab3a4f099051b0bf772317daa). The original E-R gate failed check 5. This study proceeds under a new explicit continuation request and keeps that failure. The 50% E-R bound depends on uniform permutations. We recompute the relevant optimum on each new split.

## Competing accounts

An agent might predict its own fallible reader by retaining a content-specific state and using it to answer unfamiliar counterfactuals. A simpler solution fits the effect of each memory directly from reward, then applies the learned first-order mapping. A further possibility is high predictive accuracy without independently manipulable latent components. Test these possibilities on the same maps. No requirement to beat the exact rule, reward model, or an identical relabeling.

## Independent units and temporal task

Use all 16 fresh seeds 8301 through 8316, each with its own codebook, map split, bank order, external draws, masks and initial weights. NumPy default_rng receives [34519, seed, role]. Role 1 sets the orthogonal code H by QR of a 4 by 4 normal draw and determines bank order. Roles 2–7 set the split, hidden row, evaluation nuisance maps, training nuisance maps, second missing row and proposed reward actions. Roles 10 and 11 initialize the joint and recurrent models. Both see the same role-12 batches. Role 20 supplies random subspaces. Seed zero, role 90 is used only for gradient tests. Cases within a seed are dependent.

Four possible symbols and four actions. At time zero the world is O and memory holds H[O]. At time one the world is W. Set M = W by a correct write, leave M = O on an omitted update when O differs from W, or corrupt the write to M outside {O,W}. These histories define true, stale and never-true cases. All 64 (O,W,M) triples have equal weight on new maps. Old world O is available to every model. No route label, true stored index, future outcome or test feedback enters neural prediction.

Each reset agent learns a linear operative reader A on its four code vectors using one unit-rate delta update per symbol from zero, in ascending order. A separate identically trained external reader B has no operative connection. The 256 possible four-row target maps run from 0000 to 3333 in base four and include collisions. The agent's actual current action is argmax H[M]A. Measure the four actions after writing each symbol into its store and the actual action after writing W. World action must be W. Seven outputs are W, current, four independent counterfactual outputs, and action after repair. Predict a change when predicted current and predicted post-repair actions differ. A false memory can leave the action unchanged. Require accuracy in this stratum as well as when it changes. No repair label is trained.

## Split and acquisition

Shuffle 256 map indices. Fit on the first 192 and test transfer on the remaining 64. Set q uniformly per map. For seen maps only, exclude all training histories with W or M equal to q. Also hide panel row q and a different uniformly chosen row on every training example, leaving two panel labels. The fit pool has 192 × 4 × 3 × 3 = 6,912 histories with independent uniform external maps. The familiar-reader test uses all excluded triples paired with four nuisance draws per map (21,504 cases). The new-reader test uses 64 × 64 × 4 = 16,384 cases. Reuse each evaluation nuisance draw across all histories of that map for balanced information comparisons. The q on a new map is an arbitrary diagnostic index. Neither split is used for model selection.

Neural inputs concatenate one-hot O, live memory H[M], one-hot W and the two flattened reader matrices in a fixed random order per seed. The joint model uses a single 24-unit tanh state, a 64-unit tanh layer, and seven four-way softmax readouts. No prescribed factor slots or supervised memory-index head. The recurrent comparison has the same final readout and 24-state width. It processes O, then the memory code, then W with both banks using separate input columns and a shared recurrent matrix. The recurrent weights start at .8 times a QR orthogonal matrix. Other weights are zero-mean Gaussian with standard deviations .16, .20 and .14 by layer. Biases start at zero. Use 1,800 Adam updates per model, minibatches of 128 sampled with replacement, step .006, moments .9 and .999, epsilon 1e-8 and mean cross entropy over five visible labels per example. No stopping, selection or test adaptation. Both gradient implementations must pass sampled centered differences at step 1e-5 with absolute error below 1e-6. Assert the trained readers realize all 256 target maps.

## Alternatives

* An analytic first-order controller has the codebook and bank identity. It decodes the observed memory by dot products and computes all actions from the weights. This privileged implementation check must be exact. A matched external version substitutes the disconnected reader. A stored-symbol copy uses the identity map. Older-world and current-world strategies address the actual panel at O and W respectively. A single-content strategy repeats the exact current action for every query.
* A direct table keyed by reader identity, W and M stores each observed head and uses its global training majority for an unseen cell. These keys are supplied by the analyst, making this a privileged flat control. The recurrent and reward learners receive the same raw evidence as the joint model. A dropped input in a restricted baseline is intentional.
* The reward learner gets one uniformly sampled action and binary payoff per visible training panel entry. For each of four queries regress the payoff on the two banks' corresponding action columns concatenated, using least squares without intercept. This uses a linearity prior. Predict the panel by maximizing the fitted payoff. Use the bank with larger coefficient norm to match the memory code to a query, copy W and consult the fitted panel for repair. No codebook, bank identity, true M label or evaluation reward is given. This model tests sufficiency with a structured prior, without matching compute or learning efficiency.
* Compute the best current-action accuracy without M by grouping the new cases on O, W, operative map, external map and the false flag. Sum the largest current-action count in each group and divide by all cases. This is a conditional ceiling for this restricted observer only.

## Frozen causal analysis

Fit six independent ridge probes from the frozen joint state to W, M and each reader row. The analyst may use true M on fit histories for diagnostics only. Row probes use their visible training cases. Center features and one-hot targets. Penalty .001. Use each coefficient matrix's leading three left singular vectors as its intervention subspace. No orthogonality across roles is imposed. Decode once on new cases. Use independent random rank-three QR projections for sham edits and ablations.

For each new case change W alone, M alone or one reader row alone by adding one modulo four. Recompute the actual response and donor state, holding all other inputs fixed. Donor maps may be familiar. Compare full input replacement and a state-only transplant z + (z_donor − z)P using the fitted projection P. Test the changed fields for correct direction and the other fields for stability relative to baseline. Full accuracy requires all seven donor answers. Primary accuracy uses only cases where the designated field changes (W, current or corresponding panel row). A memory rotation may collide. The separate nuisance intervention rotates all external outputs and must leave every prediction stable.

Remove one component by replacing its projection with the training centroid. Measure lost primary accuracy on the same changed subset and compare with removal of a random subspace. Require preservation of all unaffected predictions relative to baseline. W may affect W and rewrite, M may affect current, and a reader row may affect itself plus current when addressed by M and rewrite when addressed by W. These interventions test necessity for a frozen predictor with this localization method. They cannot establish that every possible encoding requires these axes. The forecasting module has no feedback path to the operative reader. Reward control is tested on corresponding input changes and the external change. It has no learned 24-dimensional state.

## Prospective decisions

Use the new-reader test except where specified. A seed must satisfy **all twelve** conditions jointly. Every minimum over roles includes all six, without selecting subspaces or seeds.

1. W accuracy ≥ .99. Joint W and current accuracy ≥ .95 separately in stale and never-true histories.
2. Current ≥ .95 and entire panel ≥ .90.
3. Familiar-reader excluded combinations have designated held row ≥ .95 and all seven correct ≥ .90.
4. Rewrite action ≥ .95. Change detection and no-change accuracy on false collisions each ≥ .93.
5. All seven correct together ≥ .90 on new readers.
6. Current exceeds the largest of the actual flag ceiling, copy, flat and matched external current scores by ≥ .15.
7. Worst train-only probe accuracy ≥ .95.
8. Worst input edit reaches ≥ .90 full, ≥ .95 on all changed fields and ≥ .98 preservation. External invariance ≥ .99.
9. Worst state transplant reaches ≥ .90 full, ≥ .95 changed, ≥ .95 primary and ≥ .98 preservation.
10. Worst primary transplant advantage over rank-matched sham ≥ .40.
11. Minimum primary loss upon removal ≥ .30 and minimum advantage of random over targeted removal ≥ .25.
12. Minimum preservation under removal ≥ .95.

Report counts per condition. Require at least 12 of 16 seeds meeting the entire conjunction for a mechanism candidate. Separately classify the reward alternative as sufficient for the behavioral challenge if ≥12 seeds each reach ≥.99 on all-seven new responses, worst input-donor full accuracy and external stability. Classify recurrent behavioral transfer at ≥.90 all-seven accuracy in ≥12 seeds. These controls are independent findings. An exact or tied solution is retained explicitly.

If behavioral transfer fails, localize the errors against the fitted reward strategy before changing architectures. If only causal localization fails, test whether overlap between the independently fitted directions or genuine dependence explains it. If all gates hold, examine the strongest remaining first-order equivalence and obtain an independent fresh confirmation with the same thresholds and controls before any success claim. No E-S outcome alone establishes Level 8. No Level 9 or consciousness inference.

Follow [the workflow](../WORKFLOW.md) and [reproduction instructions](README.md). Archive failures, parameters, per-seed and control results and hashes before replay. Do not modify thresholds after seeing outcomes.
