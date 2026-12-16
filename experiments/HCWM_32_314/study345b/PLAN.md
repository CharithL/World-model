# HCWM 3.45B v2 | Can a learner revise only the readings that changed?

**Prospective protocol · 16 December 2026 · hcwm-23**  
Baseline [68ff4548](https://github.com/CharithL/World-model/commit/68ff4548b993d15cdf471564eb272ee41a8d97ae) · [3.45A task](../study345a/PLAN.md) · [Frozen targets](../study345a/results/gates.csv) · [Execution](RESTART.md) · [Sources and inputs](sources.sha256)

## Decision and scope

Can a learner locate an unfamiliar partial change without a list of possible swaps, avoid inventing new structure on simpler tasks, protect its original knowledge, and use its own learned alternative on later returns? Compare the cost over whole lifetimes with the benefit immediately after a switch. A model that helps after a return can still be harmful overall.

The independent review of the private v1 proposal reported 14/32 passes with a loss of 0.13634 points against the C★ global reference, 29.25% first discovery and 52–60% durable creations in controls. Those data informed v2. They are exploratory and will never enter its estimates. There was no official v1 run here. The reported errors motivate separate tests of automatic rescaling, frozen estimates, changes to unselected entries, a single evidence window and resetting to initial calibration. This experiment uses non-neural estimators. The representation, mirror symmetry, prior over local alternatives, switching mechanism and memory capacity are designed by us. Even a pass would leave independent Level 9, ownership and open-ended concept discovery unresolved.

## 1. Design before outcomes

| Phase | Index | Independent lifetimes | Purpose |
|---|---:|---:|---|
| Unit checks | 0 | 1 per cell plus constructed data | Compare likelihood calculations and exercise positive and negative paths |
| Pilot | 1 | 256 × 9 = 2,304 | Mathematical checks, lifetime threshold calibration, idealized diagnostic |
| Development | 2 | 128 × 6 = 768 | Configuration selection only on original six cells |
| Confirmation | 3 | 2,048 × 6 + 512 × 3 = 13,824 | Locked results with no tuning |

The confirmation sample contains 15,174,991,872 scored decisions before fork copies, calibration or replay. Each independent life begins with 262,144 ordinary, fully audited, unscored decisions. Then follow 536 blocks of 2,048 scored decisions. Reset state only between lives. In moving cells start in either regime with equal probability. At each subsequent block boundary independently switch with probability 1/67. The mean regime lasts 137,216 decisions. Keep short periods, lives with no switch and failed detections.

Workers share no observations across lives. Within a life all learners see the same permutation, audits and outcomes. Assign a role-specific SplitMix64 stream by mixing 0x6b9423a5c41de917 XOR (phase << 52) XOR (cell << 44) XOR (zero-based life << 12) XOR role. Roles 1–6 are permutation, calibration, scored draws, regime, placebo mask and random deletions. The exact mapping is in world.hpp. Neither v1 nor 3.45A streams are reused. Deterministic replay contributes no extra sample.

## 2. World, evidence and utility

Every decision independently draws an equally likely downstream arithmetic fault or upstream source fault. H and L are binomials with 8 trials and probabilities 0.42 and 0.18. G = (H + L)/2. Ordinary arithmetic-fault probability at k is H(k)/(H(k)+L(k)). For that posterior p, let d = 0.08(p − 0.5). Repair success probabilities are 0.87 + u d with u = +1 for arithmetic or −1 for source. Draw the final symbol from its marginal and integrate out the fault conditional on the regime and symbol. This gives the same Bernoulli experiment. The posterior is evaluator-only.

| Index | Cell | Law |
|---|---|---|
| 0 | A | Ordinary throughout |
| 1 | B | Binomial(8, 0.4488) independent of fault |
| 2 | C | Alternate ordinary and reversed direction |
| 3 | D | Alternate ordinary and half-strength signal by resampling from G half the time |
| 4 | E | Fair independent sign each decision, giving G and zero predictive deviation |
| 5 | C★ | Alternate ordinary and 0 ↔ 4 mass exchange |
| 6 | T1 | As C★ with 1 ↔ 3 |
| 7 | T2 | As C★ with 2 ↔ 3 |
| 8 | T3 | As C★ with 0 ↔ 5 |

Exchange min(G(i),G(j)) probability mass in both directions. The transferred observations retain their originating conditional success law. This preserves the whole count histogram. Before calibration, randomly permute the nine symbols for the life. No learner sees the inverse, transition law, regime, cell, true counts or evaluator reward. L3 alone gets the affected pair as a mask. On A–E give L3 the permuted 0 and 4 positions. The placebo gets two uniformly chosen positions outside that mask.

Use a fair random repair on an independent quarter of scored trials. Disclose only those outcomes and actions. On free trials choose whichever repair has higher predicted payoff if it strictly beats 0.875, else abstain for the sure payment. Every trial costs 0.002. Score 100 times mean conditional expected tokens net of fees, including audits. No free outcome is disclosed. Compare C with a regime-informed rule that may use the ordinary direction or abstain separately at each symbol. For C★ and transfers allow this benchmark to choose its best global direction before seeing a symbol. The original direction wins in every partial cell. Use optimal ordinary-signed choices in the other controls.

**Timing change from v1.** All policies commit their table before the next 1,024 decisions, then receive the sufficient audit counts of that batch. No current-batch fitting before scoring. This shared delay makes updates and diagnostic snapshots unambiguous. It changes comparison with v1. A learner receives no transition notifications. Its fixed update clock is synchronized to subdivisions of the environmental grid. Treat the clock as supplied structure. The evaluator stores prefixes to share work. Any learner can reconstruct all required windows from at most 65 recent summaries. No proposal uses a later prefix. The 64 KiB policy budget counts online sufficient state, excluding the evaluator's redundant full history and deterministic prefix cache.

## 3. Calibration and mathematical feasibility

An audit with outcome y supplies x = u(y − 0.87) with E[x | symbol] = d. Initialize b with its per-symbol calibration means clipped to [−0.04, 0.04], zero if absent. Predictions are always clipped. Natural logarithms are used throughout.

Before fitting, independently construct the rational marginal and conditional probabilities. Check B and E separately, the routed-versus-direct success mass identities, a deliberate wrong mapping, both changed preferences, the 0.875 margins and the inherited ceilings. With the true changed table as candidate, compute expected log advantage in 2,048 audits at r = 1 and against the best population slope from the grid below. Average Bernoulli KL divergences over G and both actions. The latter gain bounds the expected advantage of that exact candidate against an incumbent that refits on the same window. An expectation below a cutoff does not preclude a realized crossing.

In the pilot, also let a privileged detector compare the exact changed law with the best slope of the calibrated ordinary table. Report whether any trailing window crosses the calibrated cutoff by update 31 of the first altered period, including windows that straddle onset. Compare the local detector at identical times. These are opportunity diagnostics, not additional gates. Keep T2 and failed cases. Score the full study even when diagnostic power is weak. An arithmetic, isolation, input hash, state, sham or implementation failure stops execution for a published correction.

## 4. A local alternative versus a global adjustment

An active table m gives the incumbent a single slope r from −1 through 1 in steps of 0.05. J is the maximum Bernoulli log likelihood over the grid on the current window. Concavity permits binary search, with the larger slope on a tie. For each symbol k, L(k,d) is the likelihood of its observed randomized repair outcomes with deviation d. The local predictive model places 0.85 mass on m(k) and 0.03 on each of −0.04, −0.02, 0, 0.02, 0.04. Its log score is

    M = sum_k log[0.85 L(k,m(k)) + 0.03 sum_d L(k,d)].

A fixed mixture's marginal likelihood equals the product of its successive posterior predictive probabilities. Thus the candidate assigns probabilities before the outcomes that score it. It receives no credit for an in-sample fit of the map that will later guide actions. Estimate the changed support where the summed alternative mass exceeds the incumbent mass after observing the window and at least 32 audits of that symbol are present. The support may have any size. Empty sets cannot promote.

At every update look back over 4, 8, 16, 32 and 64 complete batches since the active version started, using only lengths available. Choose the largest valid M − J, preferring the shorter window on ties. Promote only above cutoff τ. Use each selected symbol's clipped audit mean from that window. Copy all other entries without rescaling. This is sequential monitoring of overlapping predictive windows. Calibrate repeated looks empirically over the full lifetime. No universal likelihood-ratio guarantee is assumed.

**C1 before promotion.** Predict directly from m by default. Allow a temporary common multiplier only if the best grid slope beats the unscaled table by more than 6 nats and the local mixture by more than 1. Use the 4-batch decision when decisive, otherwise the 16-batch decision. Reconsider every batch. This does not create an archived version.

**Lifetime calibration.** For each A–E pilot life record the largest valid M − J before imposing any gate, relative to b over the complete life. Set τ to the maximum of 2 and the 250th smallest peak in each of the five control cells. This targets roughly 2.5% crossings per control on calibration. A first promotion requires crossing that same threshold. Independent confirmation tests actual durable errors. Set τ before development. No transfer data influence selection.

## 5. Storage, retrieval and comparisons

L6 makes at most one durable alternative to the protected original. After promotion retain two maps, with one active and one inactive. This explicit capacity assumption is a limitation. Do not apply a global multiplier or propose a third table while both exist. Start a one-sided cumulative score at zero. At each batch update it to max(0, previous + inactive log likelihood − active log likelihood). Evaluate both before refinement. At a score at least h exchange maps and clear the score. Otherwise refine a learned active entry with its accumulated audit mean if the score is below one. Reuse the promotion window as its initial evidence. Never change unselected entries, refine the original or add support after promotion. False first commitments can persist.

| ID | Estimator | Development grid in order |
|---|---|---|
| L1 | Signed least-squares scalar on b, clipped to [−1,1] | Latest 4, 8, 16, 32 batches |
| L2 | Nine exponential estimates | Half-lives 50, 100, 200, 400, 800 audited visits per symbol |
| L3 | Same update restricted to the informed mask | Same five half-lives, selected independently |
| L4 | Flexible single table. Replace any row with ≥32 audits when its clipped mean beats the working row by strictly more than λ log units | Nonoverlapping 4, 8, 16 batches crossed with λ = 2, 4, 6 |
| L5 | Overwrite, refine selected entries on each batch and allow fresh proposals against the resulting map | 0.65, 1, 1.35 times τ |
| L6 | Selective revision and retrieval | τ or τ + 1.5, each crossed with h = 3, 5, 7 |
| L5M | L5 at the exact L6 entry cutoff | No tuning |
| L5R | Same as L6 until reset to b. Discard the learned alternative on reset and allow new proposals | Same as L6 |

L2 and L3 discount the previous value by 2^(−n/half-life) and assign the remaining weight to the batch mean for that symbol. Keep untruncated internal estimates. The matched controls distinguish repeated fitting, initial reset and recall. L5M necessarily differs in subsequent proposal opportunities. The direct access interventions below are the cleaner memory test.

Use one setting per family in every cell. In development, an L6 setting is eligible if mean stable A loss is below 0.020 and the largest A–E proportion with any durable creation is at most 8%. Maximize half the C★ score plus one tenth of each A–E score among eligible settings. Other families use the same objective without this screen. Prefer lower index on exact ties. If none is eligible, declare design failure and run the best-scoring setting diagnostically only. Do not relabel a diagnostic as confirmation. Publish and verify the grid, status, lock and code before evaluation. Never tune on transfer or confirmation.

For C★ record four single changes to L6 without retuning. Freeze promoted estimates, rescale off-support entries by the winning window slope, restrict the gate to 8 batches, or always apply the 4-batch slope before promotion. Report these descriptively. They are mechanism checks within v2, not a rerun of v1.

## 6. Discovery, durability and causal intervention

Read predictions without changing them every 256 decisions. The first three snapshots per batch use its committed forecast. The fourth reads the updated table before the next observation. Count a reversal if the proposed free repair beats abstention and is opposite the true ordinary preference. Discovery requires the exact changed pair and no other reversals for four consecutive snapshots by decision 32,768 of the first altered period, including altered starts. No second attempt after return. Short periods, no altered period and misses count as failures. Separately report censored Kaplan–Meier delays through the end of that period, full-exposure conditional discovery, the fraction starting with a count-8 calibration error and discovery ignoring count 8. Keep the original all-symbol score primary.

Durability requires the same promoted version to remain active for at least 4,096 decisions. Correct durable creation requires promotion on a batch ending in the first altered period, four full subsequent active batches in that period, and exact discovery snapshots under that first continuous activation by the original deadline. Do not count a retrieval as new creation. A–E false creation means any durable alternative in the lifetime, including in the globally changing controls C and D.

Immediately before each C★ altered-to-ordinary return and each ordinary-to-altered return after an earlier altered period, copy L6. The original calibration qualifies as prior experience. Include failures. Use identical future evidence for 16,384 decisions or until the next switch or lifetime end. A fork gets no switch indicator. If there is no archive, access edits have no effect. The original path continues independently.

| Fork | Operation |
|---|---|
| Intact and sham | Continue and separately rewrite inactive values unchanged. Check equal forecasts, active ID, archived values, cumulative evidence and rewards. |
| Target | Replace the two affected inactive entries with their current active values. Clear associated refinement records and flags. |
| Random | Same edit on two uniformly sampled unaffected entries. |
| Block | Preserve inactive parameters but prevent retrieval in this fork. The evidence score may still affect refinement. |
| Closest | Secondary control using the unaffected pair closest in total absolute deviation change. Report actual displacement and exact matches. |

Compare with uninterrupted L5M and L5R over the identical windows. A correct archive before a return must recommend the optimal action on both affected readings and no erroneous repair elsewhere. Report prior correctness, access opportunities and recovery after four consecutive correct snapshots. Report no-archive and missed cases in the main analysis. Matched displacement can be impossible for a genuinely sparse change. Do not interpret a no-op as evidence of specificity.

## 7. Locked decisions and uncertainty

Apply v1's 32 comparisons to the revised policies. Net points are 100 times mean expected tokens. Use strict inequalities on adjusted bounds. C and C★ retain half the corresponding measured 3.45A gains. The two stronger claims require all component groups indicated below.

| IDs | Endpoint for L6 | Required bound |
|---|---|---|
| 1 | C vs selective distrust | Lower > 0.30460333032924813 |
| 2 | C★ vs global | Lower > 0.07042958527196891 |
| 3–6 | Discovery separately in C★, T1, T2, T3 | Lower > 0.50 |
| 7–9 | Each transfer gain vs own global rule | Lower > 0 |
| 10 | Correct durable C★ creation | Lower > 0.50 |
| 11–15 | Each A–E false creation rate | Upper < 0.10 |
| 16 | Stable A loss to known ordinary rule | Upper < 0.020 |
| 17–22 | C★ gains vs L1, L2, L4, L5, L5M and L5R separately | Lower > 0.005 |
| 23–27 | Five early effects on original returns | Lower > 0 |
| 28–32 | Same five on learned returns | Lower > 0 |

The five contrasts are sham minus target reward, random minus target reward, sham minus blocked reward, intact minus L5M reward and blocked minus sham audit log loss in natural units. Within life and return direction divide aggregate reward differences by exposed decisions, log loss differences by audits. Use zero for no exposure. Then give each lifetime equal weight. No pooling individual trials or treating forks as independent.

Use paired Student bounds for means and exact Clopper–Pearson bounds for proportions, one-sided α = 0.05/32 each. A zero-variance mean cannot pass. Retain coincident comparisons in the denominator. Report raw two-sided 95% intervals and 10,000 resampled-lifetime percentile intervals as sensitivity checks. Keep groups 1–2, 3–9, 10–16, 17–22 and 23–32 intact. Each group needs all its tests. Interpret the last group alone as causal access during early recovery. Claim correct reuse only with tests 3 and 10 as well. Claim useful selective revision only with performance, discovery, retention and utility. A full pass needs all 32 and the development screen.

Preserve lifetime aggregate gains, four-way decomposition for L4/L6, secondary sure prices 0.869, 0.879 and 0.885, coverage, first discovery, L6 creation and retrieval counts, first support mask, terminal forecast, and fork summaries. Reconstruct complete trajectories from seeds. No unreported tuning, new pair choices or stopping for success. This protocol replaces v1's learner grid, streams, update frequency and secondary outputs. It does not claim the omitted v1 sensitivities, including unpooled trackers or realized reward replays.
