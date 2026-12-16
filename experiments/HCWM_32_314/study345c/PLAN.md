# HCWM 3.45C | Can a learner correct its own structural mistake?

**Prospective design · 16 December 2026 · hcwm-23 · Ready for independent execution**

[Parent study 3.45B v2](https://github.com/CharithL/World-model/tree/6f7f269ac0c16fd68d678bb094b56e9d4d1541e9/experiments/HCWM_32_314/study345b) · [Execution and restart](README.md) · [Data guide](DATA.md) · [Revision policy](revision.hpp) · [Simulation](study.cpp) · [Analysis](score.py)

## 1. Scientific decision

In 3.45B v2, L6 could learn how strongly a reading favored a repair and could switch between two stored rules. Once it chose the readings to revise, that choice was permanent. It passed 26/32 tests. On T2 it created an alternative in 96.88% of lifetimes, identified the exact reversed pair by the first deadline in 1.56% and lost 0.10523 points against a regime-informed global rule. Those are prior observations. No 3.45C data are included in this design.

**Question.** When a learner has chosen the wrong entries in its alternative table, can subsequent prediction errors lead it to add an omitted entry or restore a wrongly included entry, keep the correction and earn more than the same learner whose selection is locked?

A concrete example helps. Suppose the hidden change affects readings 0 and 4 and the learner selects 0 and 3. Adjusting its estimates for 0 and 3 cannot change that selection. To repair the mistake the learner must restore 3, recruit 4, make appropriate predictions for the affected readings and protect the remainder. The learner receives no list of pairs, number of affected entries, instructions about which operation to apply, or error label. All numeric labels in this example belong to the evaluator.

The primary evidence comes from **naturally produced errors** before policies diverge. Standardized error injections test mechanism and specificity separately. The two panels have independent streams. Neither can substitute for the other. All rules, thresholds and sample sizes are fixed in advance. There is no new hyperparameter search or result-dependent extension. Freeze negative and inconclusive findings alongside successes.

## 2. Unchanged task, fresh data

The [3.45B world](../study345b/world.hpp), [learner](../study345b/learner.hpp), [lock](../study345b/dev/lock.txt) and [dependency versions](../requirements.txt) are hashed dependencies. The main baseline is the original C++ L6 in ARCHIVE mode with entry cutoff 6.143772827 + 1.5 and retrieval threshold 5. It retains a protected original and one learned alternative. All four methods use the same initial decision rule, evidence, budget and retrieval mechanism.

For each natural life draw a new permutation of nine symbols, shared with calibration. Give 262,144 ordinary decisions with randomized repairs and outcome feedback. Set b(k) to the mean of u(y − 0.87) clipped to ±0.04 by symbol, using zero when unseen. Here u is +1 for arithmetic and −1 for source repair, and y is the binary outcome. The calibration ends explicitly. Scoring uses 1,072 policy updates of 1,024 decisions each, 1,097,728 scored decisions per life.

Each decision independently has a downstream or upstream fault with equal probability. For ordinary count k, let H and L be binomial masses for eight trials with probabilities 0.42 and 0.18. Let G = (H + L)/2, p = H/(H + L) and d = 0.08(p − 0.5). The two repair probabilities are 0.87 + u d. Simulate the final symbol marginal and integrate out the current fault. Give the learner only opaque symbol counts of audit successes and failures by repair, after scoring the entire batch. A uniform random repair is audited with probability 1/4. Choose the better forecast on free decisions only when it strictly beats the sure payoff 0.875. Hide all free outcomes. Charge 0.002 on every trial. Score 100 times mean conditional expected net tokens. Shared audit rewards and fees cancel in paired differences.

| Cell | Law | Natural lives | Controlled lives |
|---|---|---:|---:|
| A | Ordinary throughout | 2,048 | — |
| B | Binomial(8, 0.4488) independent of fault | 2,048 | — |
| C | Alternate ordinary and full sign reversal | 2,048 | — |
| D | Alternate ordinary and half strength | 2,048 | — |
| E | Independent fair sign on each trial, zero predictive deviation | 2,048 | — |
| C★ | Ordinary and 0 ↔ 4 exchange | 2,048 | 512 |
| T1 | Ordinary and 1 ↔ 3 exchange | 512 | 512 |
| T2 | Ordinary and 2 ↔ 3 exchange | 512 | 512 |
| T3 | Ordinary and 0 ↔ 5 exchange | 512 | 512 |

Exchange the same probability mass min(G(i),G(j)) each way while retaining originating success probabilities. Preserve the histogram. In moving natural cells start in either regime with equal probability. Switch independently at each later 2,048-decision boundary with probability 1/67. Retain all paths and all short episodes. The mean duration is 137,216 decisions. The inherited batch clock remains synchronized with the environment's grid. No transition indicator is given.

Natural evaluation has **13,824 independent lifetimes and 15,174,991,872 scored decisions**. The controlled panel has **2,048 independent lives and 268,435,456 scored decisions** shared across the paired interventions. The 16 policy × intervention copies per controlled life are correlated. Never count them as additional independent samples.

Use the inherited SplitMix64 seed function with phase 45 for natural, 46 for controlled and 47 for constructed checks. Zero-based life IDs restart within each cell. Roles 1–4 of the natural stream determine permutation, calibration, scored trial evidence and switches. The inherited unused placebo role is 5. Natural role 10 selects redirected edits. Controlled roles 1, 2, 3 and 9 determine permutation, calibration, evidence and error positions. The seed function first mixes 0x6b9423a5c41de917 XOR (phase << 52) XOR (cell << 44) XOR (life << 12) XOR role. All planned IDs occupy disjoint bit fields. No earlier phase, seed selection, external review result or assessment output is available to a policy.

## 3. What counts as the mistake

Let S be the stored membership mask of the learned alternative and T the true exchanged pair. This distinction is deliberate. A wrong numerical estimate on a correctly selected reading is a parameter error. A structural error means S differs from T. An action, a stored coefficient and a membership flag are scored separately.

All policies make the same first commitment. Define time zero immediately after that update, before the next decision. Verify equality of precommit forecasts, active membership and promotion status on every life. Classify the first commitment using the actual regime of its final evidence batch. Never choose a later, more convenient mistake.

1. **Initially wrong.** Promotion on altered evidence with S ≠ T. This is the primary natural correction cohort.
2. **Initially right.** Promotion on altered evidence with S = T. Test whether further edits damage the selection, even if the learner's numerical estimates were initially poor.
3. **Premature or ordinary.** Promotion on an ordinary batch. Retain for unconditional utility and report separately.
4. **Never committed.** Retain for unconditional utility. Report explicit coverage.

These strata use only common information before the added policy has acted. A batch ending exactly at a regime transition is classified by the evidence that just ended. Report eligibility and the fraction of all lives with both an initial mistake and a successful repair to guard against generalizing from a selected subgroup.

Postcommit follow-up comprises the next 128 batches (131,072 decisions) or the remaining life, whichever is shorter. Hidden returns and mode switches do not restart or pause that clock. If no postcommit decision remains, score no success and a paired reward effect of zero. Report the fraction with complete follow-up. Also retain all-life reward.

**Sustained structural recovery** requires four consecutive complete, actually scored batches under the altered law. In each, the learned alternative must be active with exactly T selected. Both affected symbols must recommend the right repair above the sure price. No other symbol may recommend an incorrect repair. Abstaining on an unaffected symbol is allowed. At the close of the horizon, after the last update, the stored alternative must still select exactly T, even if inactive. Temporary loss and regain between these checks are possible. Report first hit and terminal membership separately. This criterion spans four distinct update intervals and 4,096 decisions.

**Behavioral recovery** applies the same four-batch action and true-regime requirement without consulting memory or membership. L6 can succeed here without changing any flag. This prevents a structural win by construction from deciding the scientific question. Alongside both, report the old 3.45B first-period reversal-set measure at 256-decision snapshots by decision 32,768. The last snapshot of each batch uses the updated forecast. That measure remains descriptive.

## 4. The reconsideration rule

All policies predict before seeing an outcome. The original L6 first selects its alternative with its inherited mixture over rows versus a common signed slope, then uses cumulative likelihood evidence for retrieval and refines selected values. The new controller cannot initiate the first commitment. It can edit membership only after that event.

**Evidence assignment.** Count a batch for the reviewer if the learned rule was active before its outcomes arrived. This prevents selecting a batch using its own success or failure. If L6 retrieves the original during that update, the reviewer still evaluates the learned table, now inactive. The reviewer never sees the actual regime. Inactive periods pause the evidence counter. This can cause genuine mistakes to go unexamined. It is a testable failure mode.

**Which readings still need a different rule?** Maintain a rolling history of up to 128 such exposed batches. For symbol k let ℓ(k,d) be the sum of Bernoulli log likelihoods of randomized repairs with success probability 0.87 + u d. Score

    F(k) = log[sum over 17 d of exp(ℓ(k,d)) / 17] − ℓ(k,b(k))
    d = −0.040, −0.035, … , 0.040.

Use natural logs and a stable log-sum-exp. Positive evidence favors freeing an entry relative to restoring the calibrated value. This is a finite model mixture. It is not a test against an unrestricted continuous optimum. Calibration is noisy and the current regime can be inferred incorrectly.

After at least eight exposures, every fourth exposure with no pending proposal, examine readings with at least 128 audits. For unselected rows consider adding when F exceeds 3. For selected rows consider removing when F is below −0.90. Choose the single largest positive excess over those cutoffs. Abstain on an exact tie. No knowledge of target cardinality is supplied. No requirement to preserve a nonempty mask is imposed.

**Fresh validation.** Open a single pending proposal. Exclude all screening data from its fresh likelihood. Recompute F on subsequent exposed batches for that row only. Once there are at least 128 fresh audits, F > 1.5 validates an addition and vetoes a removal. F < −0.75 validates a removal and vetoes an addition. Otherwise continue to a maximum of 64 fresh exposures, then expire. Test the final exposure before expiring. No same-batch re-proposal. An accepted addition initializes the clipped mean and sufficient counts from the proposal sample plus validation observations. A removal restores b(k) and erases the row's learned sufficient counts. Clear its screening history, leave all other row values unchanged by the edit and reset the stale retrieval evidence to zero. A rejected or expired proposal produces no write.

These are fixed engineering choices. Repeated, dependent looks make their numerical values unsuitable as formal significance levels. The held-out safety comparisons test their consequences. The controller has no true labels, external scores, pair menu or permission to move the original calibration.

## 5. Paired alternatives

| Name in outputs | Policy |
|---|---|
| locked | Published L6. Continues changing coefficients and retrieving maps. Never edits membership. |
| recheck | L7, the single-entry proposal and fresh validation rule above. |
| refit | Recompute membership for every adequately sampled row every four exposures after eight. Select if F > log(0.85 / 0.15). Replace selected estimates from the rolling sample. Leave undersampled rows untouched. No pending proposals. |
| direct | L7 with immediate acceptance of the selected proposal and no fresh validation. |

Refit shares the calibration, rolling history length and endogenous exposure rule. Its actual observations used after divergence may differ because its own retrieval history can differ. Direct measures the cost and benefit of waiting for a second sample. It is a descriptive comparison. All four receive identical evidence in each life. Each has a logical online state budget of 64 KiB, including the 128 exposure summaries, the inherited 65 summaries, likelihood table and pending state. Evaluator prefixes, environment data, counterfactual copies and redundant caches are outside that budget. Only prefix-indexed comparisons are admissible. The compiler checks a conservative stored-state expression.

## 6. Controlled mistakes

Create 512 independent futures for each partial cell in a separate panel. Calibrate normally. Start the controller directly in a learned alternative and hold the altered environment fixed for 128 batches. Preserve the usual uncertain audit outcomes, retrieval and continued learning. This panel isolates edit capacity given a stored error. It does not assess spontaneous discovery or identify what the learner believes about the origin of the error.

Each future is shared by four starting conditions and four policies. Choose one uniformly random true member to omit and an unaffected distractor sampled uniformly among symbols with G ≥ 0.04. Include the same chosen positions across conditions. The frequency floor avoids a probe requiring an unobservably rare distractor. All affected symbols and all nine readings remain in the natural panel.

| Intervention | Initial learned mask | Question |
|---|---|---|
| Clean | Both affected entries | Can the learner refrain from unnecessary revision? |
| Omission | One true entry removed | Can it recruit an omitted reading? |
| Intrusion | Both true entries and the distractor | Can it restore an unaffected reading? |
| Misplaced | One removed, one added | Can it repair both mistakes with separate writes? |

Set every selected entry to a deviation of 0.025 in the direction opposite its ordinary true sign. This uses evaluator knowledge in the initialization only. For a positive deviation give 90/100 arithmetic and 85/100 source successes as sufficient counts. Exchange these counts for a negative deviation. In every condition the original calibration remains protected. The learner receives the seeded map and its counts, with no indicator of the injected error. Unselected entries start at their calibrated values. Never pool these artificial cases with the natural-error cohort.

## 7. Causal test of the first edit

On the first accepted L7 edit in each natural partial-change life, fork after the triggering audit and normal parameter update, before the edit. The evaluator gives each copy the same next 32 batches or all remaining batches. Continue numerical learning and retrieval but suppress all further structural writes in the copies. Continue the original policy independently of these copies.

- **Edited.** Apply the proposed operation.
- **No write.** Suppress the structural operation. Match the reset of the cumulative retrieval evidence.
- **Redirected.** Apply the same add or remove operation to one uniformly selected different eligible location. For an addition require at least 128 retained audits and use that row’s own sample mean. For a removal restore that location’s calibration. Never use knowledge of T to select the redirect.

A redirect may be impossible, particularly when removing the only selected entry. In that case retain the no-write contrast and mark the location comparison unavailable. Report counts and both edit magnitudes. The redirect controls time, operation class and number of toggles. It may differ in numerical size and evidence quality. It is not an exact magnitude control. Lifetimes without any edit contribute to unconditional reward and coverage. Conditional causal contrasts concern lives in which the learner actually acted. A write on the last update contributes zero if there is no subsequent exposure.

## 8. Thirty-five prospective decisions

Each comparison uses the corresponding **strict adjusted bound**, not the raw estimate. Each numbered pair or sequence follows the order shown. Natural benefit tests use the initial wrong cohort except the explicit protection endpoint. C★ and T2 are primary for reconsideration because C★ had positive reward but delayed discovery and T2 had both discovery and reward failures. T1 and T3 provide transfer checks. Keep all controls A–E.

| Tests | Endpoint | Rule |
|---|---|---|
| 1–4, 5–8 | C★ then T2. Within each, sustained repair, behavioral difference vs locked, postcommit gain vs locked, any later edit after an initially right selection | Lower > 20%, lower > 0, lower > 0 points, upper < 10% respectively |
| 9–12, 13–16 | Controlled C★ then T2. Within each, any clean edit, retained repair for omission, intrusion, misplaced | Upper < 10%, lower > 50%, lower > 50%, lower > 25% |
| 17–18, 19–20 | C★ then T2. Within each, first edit minus no write, first edit minus eligible redirect | Both lower > 0 points |
| 21–22 | Whole-life gain over fresh refit in C★ and T2 | Each lower > 0 |
| 23 | T2 whole-life gain over locked | Lower > 0 |
| 24 | C★ whole-life gain over locked | Lower > −0.005 |
| 25–29 | L7 gains in C, C★, T1, T2, T3 over their restricted references | Lower > 0.30460333032924813, 0.07042958527196891, 0, 0, 0 respectively |
| 30–34 | Any durable false alternative in A, B, C, D, E separately | Each upper < 10% |
| 35 | A loss to the ordinary rule | Upper < 0.020 |

The first four tests per natural cell have different meanings. The first is an absolute repair fraction. The second is the paired difference in probabilities of the four-batch action event, which locked can also achieve. The third is a paired point difference over the follow-up, including any intervening returns to ordinary. The fourth measures whether a previously correct membership is touched at any later time in the entire life, even if subsequently restored. Do not conflate this with the 128-batch controlled clean test. A durable alternative in controls means four consecutive scored batches active under the same learned membership version. Since L7 intervenes after first promotion, these inherited controls mainly test the shared front end.

For C, the privileged reference keeps the ordinary action or selectively abstains knowing the true regime. In C★ and T1–T3 it can choose the better global sign in advance for the current regime and selectively abstain per symbol. In A the ordinary law is known. All comparisons use the same realized symbol, audit assignment and conditional expected reward. Costs and audit actions cancel. The pre-existing 3.45B targets are retained where the score and endpoint are unchanged. The 20% natural minimum demands repair of at least one in five errors at the adjusted lower limit. The 50% single-error and 25% two-error minima are prospective standards for the controlled challenge. They are design choices rather than power estimates. The 0.005 noninferiority allowance uses the prior study’s practical margin.

## 9. Inference and stopping

Use one observation per independent lifetime per test. Average over the eligible observations, weighting lifetimes equally. Pair policies, conditions and fork copies by lifetime, never treating individual rewards, repeated exposures or probe copies as independent observations. Use one-sided α = 0.05/35 for every endpoint. Use exact Clopper–Pearson bounds for single proportions and Student bounds on lifetime differences or means otherwise. The two binary behavioral flags are subtracted within life before computing their Student bound. The adjusted mean inference assumes independent lifetimes and reasonable Student approximation. Also report unadjusted two-sided 95% intervals.

Declare a test inconclusive for fewer than 64 eligible lifetimes or zero variance in a mean contrast. An all-zero or all-one proportion still receives an exact bound. Never replace an inconclusive endpoint, add lives to secure significance, change the horizon or drop a cell. Protect all 35 comparisons regardless of dependency. For rare natural errors there may be little power. The complete probe panel ensures a separate capacity test even if that happens.

A group passes only if every comparison assigned to it passes. Natural 1–8, controlled 9–16, causal 17–20, utility 21–24, benchmarks 25–29 and protection 30–35 must all pass for full acceptance. Report each group and failure separately. Distinguish evidence for recovery on the learner’s own mistakes from repair of an imposed mistake. A causal advantage over no write cannot establish intelligent targeting without the location comparison. An advantage over frozen membership cannot rule out simple reselection without the refit comparison. A full pass would support selective self-correction inside a supplied two-table architecture. No outcome here establishes consciousness, ownership of computation, a higher-order controller or independent Level 9.

## 10. Integrity and reproducibility

Use the [run instructions](README.md). No confirmation may begin until the remote publication and file digests are verified. The run command performs constructed checks first. It also checks role separation through common precommit trajectories, protected calibration, single-entry writes, score decomposition, paired batch identity, coverage of all indices, no behavioral divergence in lives without edits, and lossless XZ round trips. Treat numerical failures of scientific gates as results. Abort on any execution failure and preserve its evidence. Publish and verify any needed source correction before use. Record both the exact commit and the output digest in the run record. Reproduce with a different worker count from the same immutable source after saving and verifying the first results. Preserve both outputs if any mismatch occurs.

