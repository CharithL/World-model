# HCWM 3.45D | Does a record of past proposals improve future revisions?

**Prospective protocol, 16 December 2026.** One fixed comparison, no development runs, no search, no extension. Publish this file, source and hashes and verify the branch before building. The 3.45C independent run at 8ea7a1a381cc1f411a785d080fdb0a04daac0769 and its seven-worker replay motivated this design. The earlier data informed the hypotheses and are excluded from every D estimate.

## Scientific claims

L7 sometimes removed the correct entries, especially in T2. The 3.45C controlled comparisons did not establish a general inability to discard an extra entry. Separate three possibilities.

1. A delayed comparison of the proposed forecast with the incumbent is enough.
2. It helps to learn whether one's past proposals tend to improve forecasts. A fixed preference for additions, pooling the two operations or simply forbidding removals might explain any gain.
3. The useful history depends on which proposal mechanism will use it. Exchange the histories between paired reviewers on the same streams while keeping current evidence and the proposal generator fixed.

Call the first explanation supported only if 1–3 all pass. Require 4–10 and 15 for a useful learned advantage over the stated alternatives and transfer. Require 11–14 in addition for source specificity. Report single endpoints even when bundled claims fail. A strong overall result requires all 28. A failed superiority test does not establish equivalence. Mechanism specificity could be ordinary conditional statistical learning. The architecture, practice resets, forecast comparison and memory schema are supplied. No outcome demonstrates consciousness, self/world ownership, independent higher-order inference or HCWM Level 9. The label L9 is only a policy index.

## Disjoint worlds and unit of inference

Use the exact [3.45B world](../study345b/world.hpp), [learner](../study345b/learner.hpp), [3.45C specification](../study345c/PLAN.md), [reviewer](../study345c/revision.hpp) and [evaluator helpers](../study345c/study.cpp). The 3.45B lock remains unchanged. Each natural world draws a new permutation of nine symbols. Calibration uses 262,144 random repairs. There are 1,072 batches of 1,024 scored decisions. The agent sees only the randomized audit outcomes, approximately one quarter of decisions. Free decisions do not change the audit stream. Outcomes are revealed after the batch. All scores are computed from forecasts available before the evidence used in that update.

Use 1,024 independent lineages i = 0…1023. Each has the following worlds. Stream keys use the inherited SplitMix64 function with distinct phase, cell and world ID, and the same role numbers as in C. No shared fitted population parameter.

| Panel | Phase | World ID | Composition per lineage | Unique decisions after calibration |
|---|---:|---|---|---:|
| Practice | 48 | 12i + e | e = 0…11, alternating C★ (cell 5) and T1 (6), starting C★ | 13,488,881,664 |
| Natural evaluation | 49 | i | one each A (0), C★ (5), T2 (7), T3 (8) | 4,496,293,888 |
| Controlled evaluation | 50 | i | one T2 (7) future, 128 batches | 134,217,728 |

Total 18,119,393,280 post-calibration decisions, of which 4,630,511,616 are held-out evaluation. Exclude calibration, paired copies and forks from these totals. For the inherited generator the action laws are 0.87 ± d, with abstention worth 0.875. A is stationary. Partial changes exchange equal probability mass between counts 0 and 4, 1 and 3, 2 and 3, or 0 and 5 in C★, T1, T2 or T3. Histograms are preserved. Altered and ordinary periods start with equal probability and switch with probability 1/67 every 2,048 decisions. T2 and T3 are absent from practice. Transfer here means new pairings on a known family. The researcher knows about T2's earlier failures.

## Proposal and decision

Keep the inherited two-table core, protected baseline, update cadence, retrieval and promotion rules. L7 uses the original RECHECK policy unchanged. Locked and refit are also unchanged. L8 and L9 start from the same unvalidated candidate screen (DIRECT), including its four-exposure review cadence, 128-exposure rolling window, row minimum 128 and mixture thresholds +3 for additions and −0.90 for removals. The core processes the triggering batch before the review. An exposure requires the alternative to be active before feedback. A screen can finish after a retrieval. Inactive batches pause screening and validation. Never pass true labels, free reward, external IDs, correctness, fault status or transition times to the gate.

For a proposed row, freeze the current alternative forecast and the proposed forecast. The proposal uses the clipped screening mean on addition or the protected calibrated coefficient on removal. Shadow validation accumulates exactly 12 later active batches for that row. The incumbent remains in use and continues normal numerical learning during this wait. Compute D = log likelihood of these randomized audit outcomes under the frozen proposal minus log likelihood under the frozen incumbent. Accept only with at least one audit and D + bias > 0. Ties veto. Apply the screened estimate on addition. A removal restores the calibrated coefficient. Accepted structural changes also update counts and reset retrieval as in C. The comparison concerns a whole edit, not an isolated membership bit. The change in L8 vs L7 bundles evidence, timing and acceptance rules.

After either decision reserve the next 12 **chronological** batches for an independent-in-time forecast check. Stop new proposals during these batches. Continue the normal core updates and active rolling history. The check uses the same two frozen predictions on the addressed row, even when the alternative is inactive. This prevents selective omission of feedback following a write. It can also mix regimes. A positive later likelihood difference counts as a win and a negative one as a loss. Skip empty rows, exact ties and incomplete follow-ups. Delayed checks do not identify the unobserved causal payoff of an edit. The fork tests that separately.

## Learning and interventions

Train two paired reviewers per lineage, with identical external evidence. Both use the L9 rule online during practice. Each new world resets every state except the counts of wins and trials by operation (add or remove), recorded for all fully assessed proposals and separately for accepted proposals. Every completed assessment is used once. Define b(w,n) = clip(log((w+2)/(n−w+2)), −2, 2). A new reviewer starts at zero. This regularized log odds is a heuristic offset, not an exact Bayesian posterior. A proposal's offset is frozen at screening. Outcomes from the same proposal cannot affect its own decision.

* Source 0 uses the intact screen.
* Source 1 has a stable addressing fault. Once the screen has selected a row, scan cyclically from the next anonymous index for the first other row with the same eligible operation and at least 128 audits. If found, redirect to it and recompute the candidate from that row. Otherwise keep the original. This can change the magnitude and quality of proposals. The gate receives neither a fault flag nor a redirect indicator. Report realized redirect counts. The paired manipulation supplies heterogeneity where exchangeable independent histories would have no expected personal advantage.

Freeze all history statistics after practice. Start each assessment with an independent copy, never carry assessment evidence between cells or probes. Evaluate the following policies on intact natural and controlled worlds.

| Label | Decision |
|---|---|
| L8 | Bias zero, equivalent to history erasure |
| L9 | Own operation-specific bias for proposals, including accepted and vetoed proposals |
| swap | Same gate with the paired reviewer's history, same operation |
| pool | Own history with additions and removals combined |
| fixed | +1 on addition and −1 on removal, no learning |
| keep | L8 with every removal vetoed |
| accepted | Own operation-specific history restricted to actual writes |
| L7, refit, locked | Inherited 3.45C comparators |

On the impaired source also evaluate L8, L9 and swap on C★, T2, T3. A and controlled probes use intact only. A comparison against exchanged memories within a source changes only the history readout. The two-source contrast can be driven by either arm. Publish both arms. The accepted-only readout uses the same practice policy as L9 and is descriptive. Success of L9 alone cannot be attributed exclusively to experiences of committed edits.

## Endpoints

Reward is the difference in expected free rewards multiplied by 100 and divided by all decisions. The common audits and cost cancel. Reference is C's regime-informed restricted global direction with optimal selective abstention. Higher is better. Count natural right or wrong only when promoted on altered evidence, according to exact alternative membership at the common first promotion. Never-promoted and ordinary-promoted lives remain in whole-life reward. A damaging drop removes a true member at any later time, irrespective of eventual restoration. Any edit includes both directions.

Sustained recovery follows C. During the first 128 postcommit batches, truncated at death, require four consecutive altered batches with the alternative active, exact membership and all required actions, and exact membership after the last update of that window. Behavioral success only requires those actions over four consecutive altered batches. Each probe uses the same 128-batch fixed altered future for clean, omission, intrusion and misplaced initial sets from C. Missing and extra rows are drawn once with the original role 9 and frequency floor. These are artificial capacity tests.

At the first completed shadow decision, fork the common pre-write agent with the proposed edit applied or withheld. Reset both retrieval accumulators. Run the next 32 chronological batches with normal numerical learning and retrieval but no further structural writes. Define F as write minus withhold points. A policy comparison at this decision is F times the difference of its two write indicators. Keep vetoes and agreements. Never feed F to the learner. Use complete horizons for test 13. For 14 each source contributes zero if no complete horizon exists, averaging over all 1,024 lineages. This estimates opportunity-weighted effect. Only the L8 record stores F. Check equality of first proposals and current evidence across all matched gates. This intervention isolates which decision the offset selected, not a later chain of edits.

## Registered tests in fixed order

Unless indicated the source is intact, the method L9, the metric whole-life score, and the required one-sided adjusted lower limit strictly above zero. Each numbered endpoint is distinct.

| IDs | Group | Criterion |
|---|---|---|
| 1–3 | Fresh | T2 given right, L7 minus L8 damaging-drop probability > 0. Given wrong, L8 minus L7 sustained > −0.05. Overall L8 minus L7 > 0. |
| 4–10 | Value | T2 advantage over L8, L7, pool, fixed, keep, refit and locked, in order. |
| 11–12 | Specificity | Own minus exchanged, averaged within lineage across both sources, T2 then T3. |
| 13–15 | Specificity | T2 complete first decisions over L8. T2 first decisions over exchange averaged across sources as above. T3 overall over L8. |
| 16–19 | Natural | T2 given right, L7 minus L9 damaging-drop risk > 0 and any L9 edit upper limit < 0.10. Given wrong, sustained > 0.20 and behavioral advantage over locked > 0. |
| 20–22 | Natural | C★ given wrong sustained > 0.20. C★ overall advantage over L7 > −0.005 points. A loss upper limit < 0.020 points. |
| 23–26 | Controlled | T2 clean any edit upper limit < 0.10. Sustained repair > 0.50 for omission and intrusion separately, > 0.25 for misplaced. |
| 27–28 | Benchmark | Advantage over the restricted reference in T2 then T3. |

Use one-sided Bonferroni 0.05/28, exact Clopper–Pearson bounds for single proportions, Student bounds for lifetime means and paired differences including paired binary differences. Arithmetic averages over sources within a lineage count once. Use strict inequalities on unrounded bounds. Also report nominal two-sided 95% intervals. Fewer than 64 eligible lineages or zero variance in a mean contrast is inconclusive. The group requires every endpoint. Small effects and rare edits may be underpowered. No replacement, seed extension or parameter changes after inspection. Preserve all failed and inconclusive outcomes. All other breakdowns are descriptive.
