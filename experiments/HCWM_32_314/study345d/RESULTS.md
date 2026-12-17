# HCWM 3.45D | What did the learner learn about its own revisions?

**16 December 2026 · 11 passed, 17 failed, 0 inconclusive**  
1,024 independent lineages · 12 practice worlds per lineage · 4 natural assessment worlds and one shared probe future per lineage

## Main result

The learned history changed decisions. For an intact reviewer, the history failed to improve reward over using fresh evidence alone. The whole-life advantage of giving each reviewer its own history instead of its partner's history was concentrated in the reviewer with a deliberately introduced addressing fault. The stronger claims in the protocol failed. Independent Level 9 remains unresolved.

The [registered design](https://github.com/CharithL/World-model/blob/fc178a1a293f61a107f2f345807e2372c7274721/experiments/HCWM_32_314/study345d/PLAN.md) separates the benefit of checking a proposed change on fresh observations (L8) from adding a learned history of past proposals (L9). The original reviewer (L7) tests whether a free or calibrated row better explains the data. The two new reviewers compare the proposed and incumbent predictions directly. L9 takes account of how often previous proposals of that type predicted better on later observations, including proposals it declined. All learned biases were frozen during assessment.

### A benefit that depended on the reviewer

| Held-out task | Intact, own minus exchanged | Impaired, own minus exchanged | Prespecified mean across both | Adjusted lower bound |
|---|---:|---:|---:|---:|
| T2 | −0.001729 | +0.005154 | +0.001712 | +0.000170 |
| T3 | −0.000050 | +0.001991 | +0.000970 | +0.000018 |

Values are score points. The two combined tests passed. The arm breakdown is descriptive. In both tasks, the impaired learner benefited more from its own record than the intact one did. In fact, the intact one earned slightly more with the impaired learner's record. These data do not show that the right history is useful for each reviewer individually. No explicit representation of self was required.

With history erased, the intact L8 scored 0.000871 points higher than L9 on T2. On T3 the difference was 0.000003 points in L8's direction. Neither predeclared L9 superiority test passed. On the 658 complete T2 first-decision comparisons, the learned history changed 48 decisions. The mean consequence over all 658 was −0.011397 points over the next 32 batches. This paired comparison held current evidence fixed. The prescribed advantage of an informed first decision failed.

### Correcting an error and keeping a good model

The following comparisons use the same fresh T2 worlds for every policy. Of 1,024 lineages, 671 made an initially correct selection on altered evidence, 306 made an incorrect one and 47 were outside these two cohorts. Whole-life reward includes all 1,024. A damaging drop records any removal of a true member, including a later-restored one. It differs from the broader any-edit endpoint.

| Policy | True deletion after a correct choice | Sustained repair after an error | Whole-life score minus restricted reference |
|---|---:|---:|---:|
| L7 | 148/671 (22.06%) | 105/306 (34.31%) | −0.094181 |
| L8, fresh validation | 125/671 (18.63%) | 99/306 (32.35%) | −0.091840 |
| L9, learned history | 134/671 (19.97%) | 95/306 (31.05%) | −0.092711 |
| Fixed directional preference | 73/671 | 101/306 | −0.089923 |
| Never remove | 0/671 | 88/306 | −0.089083 |
| Rolling refit | 666/671 | 147/306 | −0.093393 |

L8 reduced the probability of a damaging deletion by 3.43 percentage points and gained 0.002341 points over L7. Both passed their adjusted comparisons. Its sustained correction difference was −1.96 percentage points, with an adjusted lower bound of −7.22. This was below the −5 point tolerance. It remains uncertain whether the loss of correction ability is acceptably small.

The no-removal rule had the highest mean reward in this T2 comparison. It could never remove an extra entry on an imposed intrusion. Rolling refit recovered the most natural mistakes in this table, with extensive subsequent editing of correct sets. These outcomes distinguish reward, repair and preservation. No single ranking captures all three.

L9 edited 154 of 671 initially correct T2 selections (22.95%), above the 10% cap. It improved action success by 29.41 percentage points over locked membership among initially wrong T2 choices. On C★, L9 sustained 65 of 94 corrections (69.15%). The 3.45C and 3.45D samples are different. Between-policy comparisons above use only the contemporaneous D controls.

### What the learner was rewarded for remembering

During intact practice, 2,074 of 5,295 assessed addition proposals (39.17%) and 1,759 of 2,975 removal proposals (59.13%) improved later prediction. Mean offsets were −0.239 for adding and +0.145 for removing. In the impaired reviewer, only 4,241 of 17,074 removal proposals (24.84%) improved later prediction. The mean removal offset was −0.733. Across 1,024 intact histories, 127 had no assessed removal. These pooled event counts are descriptive and correlated within lineage.

A plausible explanation is that stronger practice worlds taught the intact agent to favor removal, a costly bias on weak T2 evidence. Another possibility is a mismatch between short-term prediction and long-term reward. The protocol does not distinguish these explanations. The separate readout trained on accepted proposals only also had a lower mean intact T2 score than L8. This was descriptive.

### Controlled T2

| Starting condition | L9 event | Observed | Required |
|---|---|---:|---:|
| Already correct | Any edit | 133/1,024 (12.99%) | Upper bound below 10% |
| Missing one entry | Sustained recovery | 504/1,024 (49.22%) | Lower bound above 50% |
| Extra entry | Sustained recovery | 492/1,024 (48.05%) | Lower bound above 50% |
| One entry misplaced | Sustained recovery | 88/1,024 (8.59%) | Lower bound above 25% |

All four failed. The clean condition held the regime fixed. Regime switching alone cannot explain the unnecessary edits.

### Decision record

| Group | Passed | Failed test IDs |
|---|---:|---|
| Fresh validation | 2/3 | 2 |
| Value | 1/7 | 4–9 |
| Specificity | 2/5 | 13–15 |
| Natural outcomes | 5/7 | 16–17 |
| Controlled outcomes | 0/4 | 23–26 |
| Benchmarks | 1/2 | 27 |

No group passed in full. See results/tests.csv for the exact 28 point estimates, sample sizes, directions, thresholds, adjusted bounds, decisions and nominal intervals. The family used one-sided 0.05/28. A failure to clear a threshold does not establish equality or superiority in the opposite direction.

## Provenance and scoring correction

The initial simulation used [fc178a1a293f61a107f2f345807e2372c7274721](https://github.com/CharithL/World-model/commit/fc178a1a293f61a107f2f345807e2372c7274721) with eight workers, after publication and verification. The 18,119,393,280 post-calibration decisions comprised 13,488,881,664 in practice and 4,630,511,616 in evaluation. Paired copies do not multiply the sample.

The original consistency check confused the 128-batch recovery window with lifetime end. It stopped before tests were computed. [34c7b648846a9343a64888f8147f922d0e41aac0](https://github.com/CharithL/World-model/commit/34c7b648846a9343a64888f8147f922d0e41aac0) fixes that check. The archived C++ outcomes, protocol and all statistical criteria stayed unchanged. This is the commit for a fresh run. All 32 uncompressed hashes matched the originals. Rescoring from the lossless archives reproduced the five tables and raw hash list byte for byte. The output manifest SHA-256 is 968535d230f2ec920f220920cce829f36f814c877f6d93b8c0d9349625edfbc5. The original trace and checks are preserved separately. Recomputing the summaries is distinct from regenerating the simulations.

## Recommended next test

Vary practice difficulty and the feedback used to assess a revision independently. Compare short-term prediction with the later reward difference between keeping and changing the same model. Keep the no-removal, fixed-direction and fresh-evidence controls. Reserve a new test pairing. A useful history should help an intact reviewer protect correct choices and repair errors under matched conditions, then transfer. No subsequent experiment has been launched.
