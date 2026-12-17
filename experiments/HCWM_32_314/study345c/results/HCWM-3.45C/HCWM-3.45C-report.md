---
title: "HCWM 3.45C"
subtitle: "Independent execution and audit · 16 December 2026"
lang: en
---

## Decision

**27 of 35 passed. Eight failed. None were inconclusive.** Only the protection group met every registered requirement. All failures occurred in the weaker T2 exchange. This was one complete prespecified run, with no retuning, added lives or replay.

**L7 sometimes repaired its own earlier selection.** On C★, it retained the correct set and produced the required actions in 136 of 182 naturally mistaken lives. In 59 of those lives, the locked policy never produced the required action sequence. T2 also showed genuine changes to the stored set, with 61 sustained repairs in 145 mistakes, including 53 repairs accompanied by an action success absent under locked membership.

**The evidence supports a limited form of structural error correction.** The controller compared fresh observations with a protected baseline, then added or removed a table entry. Simpler rules also corrected the table. T2 exposed frequent deletion of true entries and a net loss against the restricted benchmark. The experiment does not establish that the learner represents its own reasoning, understands why it made a mistake or independently acquired an integrated reflective self-model.

| Claim | Pass | Fail | Inconclusive | Failed IDs |
|:---|---:|---:|---:|:---|
| Natural | 7 | 1 | 0 | 8 |
| Controlled | 4 | 4 | 0 | 13, 14, 15, 16 |
| Causal | 3 | 1 | 0 | 19 |
| Utility | 3 | 1 | 0 | 22 |
| Benchmarks | 4 | 1 | 0 | 28 |
| Protection | 6 | 0 | 0 | None |
| **Total** | **27** | **8** | **0** | **All in T2** |

## Natural mistakes and behavior

The partial-change cells swap equal probability mass between two hidden readings. C★ uses 0 and 4, T1 uses 1 and 3, T2 uses 2 and 3, and T3 uses 0 and 5. A new permutation hides the identities in each life. The learner initially chooses an alternative set using the same rule under all policies. The evaluator classifies this first commitment using the law that produced the last evidence batch.

A **sustained repair** requires four consecutive scored batches under the altered law with the alternative active, the exact pair selected, both required repairs correctly recommended above the sure payoff, and no wrong recommendation elsewhere. The stored pair must still be exact after the last update of the 128-batch follow-up, truncated at death. A correct set can be lost and recovered between these checks. **Behavioral success** uses the same four-batch action criterion without requiring a particular table or mask.

| Cell | All lives | Wrong | Right | Promoted in ordinary | Never | Full follow-up among wrong | Sustained / wrong | Sustained / all lives from wrong |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| C★ | 2,048 | 182 | 1,833 | 30 | 3 | 182 | 136 / 182 (74.73%) | 6.64% |
| T1 | 512 | 64 | 442 | 6 | 0 | 64 | 43 / 64 (67.19%) | 8.40% |
| T2 | 512 | 145 | 340 | 12 | 15 | 144 | 61 / 145 (42.07%) | 11.91% |
| T3 | 512 | 60 | 448 | 4 | 0 | 60 | 44 / 60 (73.33%) | 8.59% |

The T1 and T3 cohort rates are descriptive. Their only registered decisions concern lifetime benchmark gains. The larger unconditional correction fraction in T2 reflects more opportunities to correct mistakes. Its conditional success was lower.

| Initially wrong | C★ | T2 |
|:---|---:|---:|
| Edited at any later point | 175 / 182 | 125 / 145 |
| Edited within the follow-up | 151 | 84 |
| First edit closer to the true set, among all later editors | 175 / 175 | 109 / 125 |
| At least one structural and behavioral hit | 136 | 63 |
| Exact set at end of follow-up, regardless of actions | 151 | 69 |
| Hit and exact at end of follow-up | 136 | 61 |
| Of the sustained repairs, exact again at life end | 134 | 58 |
| Median batches to first hit among hits | 32 | 64 |
| Both L7 and locked achieved behavioral success | 94 | 11 |
| Only L7 achieved behavioral success | 59 | 55 |
| Only locked achieved behavioral success | 0 | 0 |
| Neither achieved behavioral success | 29 | 79 |
| Postcommit gain over locked, points | +0.093325 | +0.039050 |

The paired action comparison matters because locked membership cannot fix a wrong set by definition. Locked can still improve its numerical estimates and choose the right actions. On C★, **77 of the 136** structural successes also had successful locked actions. Many fixes therefore made the stored set more accurate without creating a new behavioral success. The 59 additional C★ action successes and 55 additional T2 successes establish behavioral effects beyond getting the mask right.

The original early discovery measure also tells a different story. L7 found the reversal set by 32,768 decisions of the first altered episode in 781 / 2,048 C★ lives (38.13%) and only 4 / 512 T2 lives (0.78%). Locked reached 771 / 2,048 and 4 / 512 respectively. Later repair does little for early T2 discovery.

## Controlled interventions

Each cell supplied 512 independent futures. The four conditions and four methods share each future. Clean counts any edit. Other columns count retained structural and behavioral recovery after the evaluator injected a known error. The numbers in this table are event counts out of 512.

| Cell | Clean edits ↓ | Omission repaired ↑ | Intrusion repaired ↑ | Misplaced repaired ↑ |
|:---|---:|---:|---:|---:|
| C★ | 3 (0.59%) | 480 (93.75%) | 466 (91.02%) | 459 (89.65%) |
| T1 | 4 | 471 | 449 | 430 |
| T2 | 74 (14.45%) | 258 (50.39%) | 280 (54.69%) | 76 (14.84%) |
| T3 | 11 | 478 | 464 | 434 |

C★ passed all four controlled tests. T2 failed all four. The T2 single-error estimates exceeded 50%, but their one-sided adjusted lower limits were 43.73% and 48.00%. These are failures under the registered rule. They do not prove the population rates fall below 50%.

The T2 misplaced condition had only 39 active batches on average, compared with 119.13 in C★. In T2, 263 of 512 misplaced lives never edited and 59 had fewer than eight active batches, the minimum to screen. Inactivity alone cannot explain every failure. The controlled starts use evaluator-selected rows with deliberately reversed estimates, and the altered regime stays fixed. They measure capacity under imposed conditions. They cannot establish spontaneous discovery.

## First-edit interventions

After the first L7 write was proposed and validated, the evaluator compared copies with that write applied, blocked or redirected. All copies reset their retrieval evidence and then updated coefficients and retrieved tables for up to 32 more batches without additional structural writes. Positive points favor the actual edit. The samples include edits after initially correct or ordinary promotions.

| Cell | Edits | Eligible redirects | Mean future batches | vs no write | vs redirect | Actual / redirect mean absolute change on matched lives |
|:---|---:|---:|---:|---:|---:|---:|
| C★ | 258 | 258 | 32.00 | +0.090935 | +0.266531 | 0.02938 / 0.03279 |
| T1 | 74 | 74 | 32.00 | +0.179174 | +0.364772 | 0.03000 / 0.02312 |
| T2 | 208 | 196 | 31.84 | +0.041471 | +0.111871 | 0.02409 / 0.01690 |
| T3 | 83 | 83 | 32.00 | +0.093517 | +0.173170 | 0.03386 / 0.02262 |

No first edit had zero future batches. C★ passed both causal contrasts. T2 beat a redirected write. Its comparison with no write had an ordinary 95% interval of [+0.003027, +0.079916] but an adjusted lower bound of −0.017395. The registered benefit over doing nothing failed.

**Why the two comparisons differ.** On 196 matched T2 lives, actual writes gained 0.045071 over no write and redirects lost 0.066800 against no write. Together these yield the 0.111871 advantage. On C★, redirected writes lost 0.175597 against no write. A poor redirect can make the actual write look particularly good. The redirect changes a different row with different evidence and often a different numerical displacement. The interventions jointly change membership, coefficients, learning counts and subsequent updates. They do not isolate the effect of a membership bit alone.

## Where the simpler explanations succeed

The following decompositions are **exploratory analyses of the same records**. They do not change any decision or supply new independent lives.

| Cell and method | Natural repairs / wrong | Action successes / wrong | Later edits / right | Whole-life gain over restricted reference |
|:---|---:|---:|---:|---:|
| C★ locked L6 | 0 / 182 | 94 / 182 | 0 / 1,833 | +0.100055 |
| C★ L7 | 136 / 182 | 153 / 182 | 76 / 1,833 | +0.106598 |
| C★ fresh refit | 140 / 182 | 154 / 182 | 1,582 / 1,833 | +0.096563 |
| C★ direct | 143 / 182 | 157 / 182 | 561 / 1,833 | +0.104861 |
| T2 locked L6 | 0 / 145 | 11 / 145 | 0 / 340 | −0.104346 |
| T2 L7 | 61 / 145 | 66 / 145 | 74 / 340 | −0.093568 |
| T2 fresh refit | 66 / 145 | 79 / 145 | 339 / 340 | −0.096982 |
| T2 direct | 62 / 145 | 79 / 145 | 178 / 340 | −0.099277 |

**Fresh reselection.** The refit rule repeatedly selects rows from the rolling evidence. It repaired more natural mistakes in both primary cells. L7 earned significantly more overall than refit on C★ under the registered criterion. On T2 the observed advantage was +0.003414 with an adjusted lower bound of −0.003328. In T2, L7 lost 0.023020 points to refit among initially wrong lives and gained 0.014412 among initially right lives. L7's distinctive benefit appears to be restraint when the existing selection is good.

**Immediate acceptance.** Direct applies the same selected write without fresh validation. It produced more repairs and more edits to correct sets. L7's overall mean advantage over direct was +0.001737 on C★ and +0.005709 on T2. This comparison was descriptive. It offers no registered proof that fresh validation is necessary.

**Action preference.** Static preference alone cannot account for observed changes to individual stored membership flags followed by changed behavior on the same streams. A first-order adaptive rule can. The likelihood comparison tests a row against calibration. It does not require a representation of the learner's own past decision process. Neither a self/world distinction nor a model of the origin of its errors was identified here.

## What went wrong in T2

**Adding and removing entries had opposite effects.** The table covers the first accepted edit across all natural partial-change lives where L7 acted. A closer mask has fewer incorrect membership bits, regardless of the currently active regime.

| First operation | Moved closer | Mean points vs no write | Positive / zero / negative effects |
|:---|---:|---:|---:|
| C★ addition | 69 / 139 | +0.160251 | 70 / 37 / 32 |
| C★ removal | 109 / 119 | +0.009968 | 29 / 78 / 12 |
| T2 addition | 99 / 104 | +0.220402 | 89 / 9 / 6 |
| T2 removal | 13 / 104 | −0.137459 | 31 / 6 / 67 |

T2 removed a true member in 91 of 104 first removals. Of these 91, 56 removed reading 2 and 35 removed reading 3. Only 23 of 91 happened on an ordinary batch. Even under the altered law the controller often validated removal of a real change. In the 74 T2 lives edited after a correct first choice, 69 first edits removed a true member. The mean first-edit effect against no write was −0.199372 for editors starting right and +0.189742 for editors starting wrong. The sign reversal is descriptive, since the initial cohorts differ and the edit type was selected from evidence.

**Timing and weak signals both matter.** In T2, 61 of the 145 initial mistakes saw no write within follow-up. Of 84 lives with a timely write, 74 first moved closer, and 61 met the full sustained criterion. The first in-window edit occurred after a median of 54 batches in T2 and 25 in C★ among editors within the window. T2 initially wrong lives averaged 91.81 truly altered batches but only 76.12 batches with the alternative active. These are separate totals. Their difference does not measure missed exposure exactly. Inactive periods pause the reviewer, and some active evidence comes from the ordinary law.

| Cell | Mean ideal evidence per altered batch, nats | Altered deviations on the two readings | Expected maximum gain over restricted rule with 50% altered, points |
|:---|---:|:---|---:|
| C★ | 0.9642 | +0.03050, −0.02059 | 0.18559 |
| T2 | 0.2173 | +0.01189, −0.00757 | 0.07890 |

These are analytic reference calculations, independent of the measured outcomes. For each affected reading, take the Bernoulli Kullback–Leibler divergence of the true altered success law from the true ordinary law, average over the two randomized repairs and multiply by 256 expected audits times the symbol probability. Summing yields about **4.4 times** as much evidence for C★. This ideal comparison uses true distributions. The actual finite mixture competes against a noisy calibration. In T2, reading 3 beats abstaining by only 0.00257 expected tokens on a free choice. There is real information in the audits, but less room for delay and estimation error. The data do not isolate a unique cause.

**The reward deficit is localized.** The four contributions below sum to the measured difference from the restricted reference, up to rounding. L7's T2 loss on the affected readings during the altered law alone was 0.07473 points. Locked lost 0.08657 there. Improving over locked left a large deficit.

| L7 | Ordinary other | Ordinary pair | Altered other | Altered pair | Total |
|:---|---:|---:|---:|---:|---:|
| C★ | −0.000813 | −0.020774 | −0.004910 | +0.133094 | +0.106598 |
| T2 | −0.000362 | −0.017558 | −0.000920 | −0.074728 | −0.093568 |

## Protection and harm

The natural safety endpoint counts any later edit to an initially correct set over the whole life. A touched set can be restored. The controlled clean endpoint uses only the 128 fixed altered batches.

| Natural cell | Initially right | Edited later | Wrong at follow-up end | Wrong at life end |
|:---|---:|---:|---:|---:|
| C★ | 1,833 | 76 | 10 | 5 |
| T1 | 442 | 13 | 2 | 0 |
| T2 | 340 | 74 | 30 | 17 |
| T3 | 448 | 22 | 0 | 0 |

Among initially correct natural lives, mean postcommit reward differences from locked were −0.000704 points in C★ and −0.015928 in T2. On clean probes L7 lost 0.000515 and 0.013912 points respectively to locked. Two C★ clean probes and 54 T2 clean probes ended with a wrong set.

| Control | Durable false alternatives / 2,048 | L7 whole-life points vs reference | Points vs locked |
|:---|---:|---:|---:|
| A | 7 | −0.002453 | +0.000004 |
| B | 2 | −0.151137 | +0.000008 |
| C | 0 | +0.518284 | 0.000000 |
| D | 7 | −0.032790 | +0.000006 |
| E | 3 | −0.148491 | +0.000015 |

The A–E durable counts equal those under locked membership. These tests largely evaluate the shared initial promotion rule. The only registered absolute loss cap applies to A. B and E still show material losses against their informed references despite passing the durable-creation checks.

## All 35 preregistered decisions

For single proportions the estimate column gives the event count followed by the rate. Paired behavior differences use percentage points (pp). Other numeric effects use score points, where 1 point equals 0.01 token per decision. Lower limits must strictly exceed the given minimum. Upper limits must fall strictly below the cap. The table rounds for display. Full precision, SDs and ordinary two-sided 95% intervals are in the original tests table. Decisions use unrounded bounds.

| ID | Cell | Endpoint | n | Estimate | Adjusted bound | Required | Decision |
|---:|:---|:---|---:|---:|---:|:---|:---|
| 1 | C★ | Sustained repair after a mistake | 182 | 136 / 74.73% | 64.09% | &gt; 20.00% | **PASS** |
| 2 | C★ | Behavioral advantage over locked | 182 | 32.42 pp | 21.90 pp | &gt; 0.00 pp | **PASS** |
| 3 | C★ | Postcommit gain over locked | 182 | 0.093325 | 0.060157 | &gt; 0.000000 | **PASS** |
| 4 | C★ | Any later edit after a correct choice | 1833 | 76 / 4.15% | 5.73% | &lt; 10.00% | **PASS** |
| 5 | T2 | Sustained repair after a mistake | 145 | 61 / 42.07% | 30.06% | &gt; 20.00% | **PASS** |
| 6 | T2 | Behavioral advantage over locked | 145 | 37.93 pp | 25.66 pp | &gt; 0.00 pp | **PASS** |
| 7 | T2 | Postcommit gain over locked | 145 | 0.039050 | 0.019811 | &gt; 0.000000 | **PASS** |
| 8 | T2 | Any later edit after a correct choice | 340 | 74 / 21.76% | 29.08% | &lt; 10.00% | **FAIL** |
| 9 | C★ | Any clean edit | 512 | 3 / 0.59% | 2.44% | &lt; 10.00% | **PASS** |
| 10 | C★ | Omission repaired | 512 | 480 / 93.75% | 89.90% | &gt; 50.00% | **PASS** |
| 11 | C★ | Intrusion repaired | 512 | 466 / 91.02% | 86.63% | &gt; 50.00% | **PASS** |
| 12 | C★ | Misplacement repaired | 512 | 459 / 89.65% | 85.04% | &gt; 25.00% | **PASS** |
| 13 | T2 | Any clean edit | 512 | 74 / 14.45% | 19.62% | &lt; 10.00% | **FAIL** |
| 14 | T2 | Omission repaired | 512 | 258 / 50.39% | 43.73% | &gt; 50.00% | **FAIL** |
| 15 | T2 | Intrusion repaired | 512 | 280 / 54.69% | 48.00% | &gt; 50.00% | **FAIL** |
| 16 | T2 | Misplacement repaired | 512 | 76 / 14.84% | 10.51% | &gt; 25.00% | **FAIL** |
| 17 | C★ | First edit vs no write | 258 | 0.090935 | 0.051761 | &gt; 0.000000 | **PASS** |
| 18 | C★ | First edit vs redirect | 258 | 0.266531 | 0.218782 | &gt; 0.000000 | **PASS** |
| 19 | T2 | First edit vs no write | 208 | 0.041471 | -0.017395 | &gt; 0.000000 | **FAIL** |
| 20 | T2 | First edit vs redirect | 196 | 0.111871 | 0.061644 | &gt; 0.000000 | **PASS** |
| 21 | C★ | Lifetime gain vs refit | 2048 | 0.010034 | 0.007298 | &gt; 0.000000 | **PASS** |
| 22 | T2 | Lifetime gain vs refit | 512 | 0.003414 | -0.003328 | &gt; 0.000000 | **FAIL** |
| 23 | T2 | Lifetime gain vs locked | 512 | 0.010778 | 0.004691 | &gt; 0.000000 | **PASS** |
| 24 | C★ | Noninferiority vs locked | 2048 | 0.006543 | 0.003976 | &gt; -0.005000 | **PASS** |
| 25 | C | Gain vs restricted reference | 2048 | 0.518284 | 0.503391 | &gt; 0.304603 | **PASS** |
| 26 | C★ | Gain vs restricted reference | 2048 | 0.106598 | 0.102469 | &gt; 0.070430 | **PASS** |
| 27 | T1 | Gain vs restricted reference | 512 | 0.095511 | 0.086412 | &gt; 0.000000 | **PASS** |
| 28 | T2 | Gain vs restricted reference | 512 | -0.093568 | -0.100694 | &gt; 0.000000 | **FAIL** |
| 29 | T3 | Gain vs restricted reference | 512 | 0.056903 | 0.051073 | &gt; 0.000000 | **PASS** |
| 30 | A | Durable false creation | 2048 | 7 / 0.34% | 0.93% | &lt; 10.00% | **PASS** |
| 31 | B | Durable false creation | 2048 | 2 / 0.10% | 0.53% | &lt; 10.00% | **PASS** |
| 32 | C | Durable false creation | 2048 | 0 / 0.00% | 0.32% | &lt; 10.00% | **PASS** |
| 33 | D | Durable false creation | 2048 | 7 / 0.34% | 0.93% | &lt; 10.00% | **PASS** |
| 34 | E | Durable false creation | 2048 | 3 / 0.15% | 0.61% | &lt; 10.00% | **PASS** |
| 35 | A | Loss to the ordinary rule | 2048 | 0.002453 | 0.002953 | &lt; 0.020000 | **PASS** |

**Reading the failures.** IDs 8 and 13 show excessive edits to correct T2 selections. IDs 14 and 15 miss the lower-bound requirements despite estimates above 50%. ID 16 shows low two-error recovery. IDs 19 and 22 do not establish superiority to no write and fresh refitting respectively. ID 28 shows a clear T2 deficit against the restricted reference. A failure to clear a superiority margin does not establish equivalence or inferiority. Test 24 is a noninferiority comparison against −0.005.

## Mathematical and computational review

**What is learned.** In ordinary calibration, two binomial masses H and L for eight trials with probabilities 0.42 and 0.18 yield symbol mass G = (H + L)/2. The success deviation is 0.04(H − L)/(H + L). The expected signed residual u(y − 0.87) equals the deviation under randomized repair. Its empirical mean is clipped to ±0.04. A partial exchange transfers the smaller symbol mass in both directions, preserving the symbol histogram. A free action is selected only when its forecast exceeds 0.875. Audit actions and the fixed charge cancel in paired contrasts. The reported net score uses conditional expected reward, so it measures average decision quality under the simulator. It is not an observed survival rate.

**Learning sequence.** A lifetime starts with 262,144 ordinary randomized calibration decisions. The C++ lock check yields entry cutoff 7.643772827 and retrieval threshold 5. The initial learned set comes from the inherited five-point row mixture against a common slope, with a protected original and a learned alternative. The online reviewer sees only audits assigned while the alternative was active before feedback. It keeps up to 128 exposures and compares a uniform 17-point Bernoulli likelihood mixture with each calibrated row via a stable log-sum-exp. It first screens at eight exposures, then every four when free, with 128 audits required for a candidate. It proposes at most one change. Addition needs a score above 3 and removal below −0.90. A disjoint validation sample of at least 128 audits must cross +1.5 or −0.75 in the appropriate direction within 64 active exposures. Opposite evidence vetoes the write. The C++ code tests the last exposure before expiry. Repeated dependent looks preclude interpreting those local scores as formal error rates.

**Inference.** Cases are paired by life. One-sided alpha is 0.05 / 35, exactly 1 / 700. Single-proportion bounds are Clopper–Pearson. All other registered means, including the within-life difference of binary outcomes, use Student bounds with sample SD. The family correction accommodates dependence across tests, while mean bounds rely on an approximation for the independent lifetime samples. Fewer than 64 eligible lives or zero variance in a mean comparison would be inconclusive. No endpoint met either exclusion. Degenerate single proportions remain eligible, including test 32.

**Implementation findings.** I found no discrepancy that changes a registered decision. The following limitations matter for interpreting or reusing the files.

- In `study.cpp` lines 119–143, an unavailable redirect leaves a copy in the no-write state. Its reported random contrast is then a placeholder equal to the no-write comparison. Twelve T2 lives lack a redirect. The registered scorer correctly requires the match flag. Using every row would misstate test 20.
- In `score.py` lines 144–151, the cohort field `first_helpful` divides by all cohort members, including lives with no edit. It is the joint rate of editing and improving the mask. The T2 natural wrong cohort therefore has 109 / 145 in that field and 109 / 125 among actual editors. Also, `edited` spans the full life, while the hit and retention fields stop at the follow-up.
- In `study.cpp` lines 173–195, an initial promotion on the very last update would leave the follow-up `end_exact` field at zero even if the stored set were correct. The plan assigns no success when there is no follow-up, so this is a descriptive edge case. There were zero such lives here.
- In `score.py` lines 113–116, equality of total gains when L7 never edits is weaker than equality of every action. I also verified the available per-life action-event times, structural outcomes, retrieval counts, active exposure, discovery times and final masks. Raw records omit action-by-action traces, so exact trajectory equality cannot be independently recovered from the output alone.
- In `score.py` line 45, bounds for a hypothetical one-life proportion would be blank even though an exact interval exists. All actual decision samples had at least 145 observations. This edge case had no effect.
- The 40,632-byte online state calculation is a logical storage bound. The implementation also allocates full prefix and forecast caches outside that bound. Review of `learner.hpp` and `revision.hpp` found prefix-indexed reads and no use of the future regime or target by the policy. The synthetic future-invariance check covers one short constructed path. It is not an exhaustive proof.
- The evidence window and validation scheme can include ordinary observations, can be paused by retrieval, and can reuse earlier observations in later screens. The protected comparison is the same noisy initial calibration throughout. The refit and direct baselines share that front end, yet their active windows may diverge after edits. None of these comparisons identifies a uniquely reflective mechanism.
- The correct representation is defined externally as the exact exchanged pair. Innocuous extra rows can fail the structural endpoint while producing correct behavior. The four-batch event can also occur before the end of follow-up. Passing it does not guarantee uninterrupted retention. The two time points and the action comparison are therefore both reported.

## Verification and provenance

The [requested commit](https://github.com/CharithL/World-model/commit/dc95691bce2627cc1838ed3f71ae4bb0f005e8c2) and branch `hcwm-23` resolved to the same SHA. Direct Git transport failed TLS certificate validation. I retrieved the exact source and dependencies via the read-only GitHub connector at the full SHA. I checked all 14 retrieved files by Git blob identity, compared the source-manifest digest with the published preflight record and verified all 11 SHA-256 entries before and after execution. I verified the source subset directly without a full Git checkout. No repository content was changed.

| Record | Value |
|:---|:---|
| Source commit | `dc95691bce2627cc1838ed3f71ae4bb0f005e8c2` |
| Source manifest SHA-256 | `c215e9b17fc2d72398ecc9abee2e963f94115b360a4524e22088d0ffc0e11eb7` |
| Output manifest SHA-256 | `603bfd7ae47797657b33c7af33117c233f316cd3aaae2f177411e095dfd38f53` |
| Raw batch list SHA-256 | `19d94842b272227467c838de478410718ee62b44f0519aaf4dfd24813944c9c4` |
| Platform | Linux x86-64, GCC 14.2.0 with OpenMP, XZ and liblzma 5.8.1 |
| Python | 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 |
| Invocation | Published run script with a fresh absolute output path and 8 workers |
| Run | 16 December 2026, 23:52:00–23:52:37 UTC, exit 0, elapsed 36.954 s |
| Natural | 108 batches, 13,824 lives, 15,174,991,872 scored decisions |
| Controlled | 16 batches, 2,048 independent futures, 32,768 paired rows, 268,435,456 shared scored decisions |

The virtual environment used the matching preinstalled packages with an offline requirements check. The compiler options, published code, lock, samples, streams and thresholds were unchanged. The run included the constructed C++ and Python checks. The handoff calls for a separate worker-count replay only after verified publication. No GitHub writes or second production run were made.

**Independent cross-check.** Outside the study directory I loaded the raw uncompressed CSV files, checked all 124 decompression round trips and all 134 manifest entries, regenerated the symbol permutations, switch schedules and injected positions from their seed roles, and checked cohort assignment, write timing, thresholds, masks, horizon and gain identities. I recomputed the 35 endpoints without importing the published scoring module. The calculation inverted binomial tails and the Student tail via the incomplete beta integral. All 35 decisions, all six groups and every sample size agreed. The largest absolute difference across estimates, SDs, bounds, thresholds and ordinary 95% limits was 2.34 × 10⁻¹⁵ or less. This is an independent analysis of the recorded outcomes. It does not independently reimplement every simulated decision.

## Files and verification

The archive contains the original summaries and tests under `output/`, all 124 original CSV batches and sidecar digests in `output/batches/`, their compressed copies in `output/records/`, and the execution and verification logs in `logs/`. The compiled engine is omitted as allowed by the handoff. Its digest is logged. The read-only audit scripts and extra descriptive CSVs are under `audit/`. The exact [published source folder](https://github.com/CharithL/World-model/tree/dc95691bce2627cc1838ed3f71ae4bb0f005e8c2/experiments/HCWM_32_314/study345c) and its sibling dependencies are identified in `logs/remote.json`.

After extracting the archive, run these checks from its top-level study directory.

```bash
sha256sum -c SHA256SUMS
(cd output && sha256sum -c manifest.sha256 && sha256sum -c raw.sha256)
```

To repeat the independent calculations in a working copy with the same Python versions, run `python3 audit/independent.py` followed by `python3 audit/diagnostics.py`. These scripts read the existing output and write only audit tables. For optional source verification, place the pinned repository checkout at `source/` within the extracted folder and run `python3 audit/verify_source.py`. The full filename and blob list is in the remote log.
