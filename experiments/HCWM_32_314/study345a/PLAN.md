# HCWM 3.45A — What can a change in reliability explain?

**Revision 3 for review · 16 December 2026 · Mathematical feasibility only**

This draft replaces the v2 proposal for a future run. It leaves v2 and the reviewer's data intact. The figures below come from the supplied checks, published probabilities and arithmetic. No HCWM 3.45 calculation program, timing benchmark, simulation or training has run.

## 1. Decisions proposed before publication

| Decision | Proposed choice | Scientific reason |
|---|---|---|
| How flexible is C1? | Allow a single signed reliability factor between −1 and 1. Keep a separate comparison limited to 0 through 1. | Give a simple sign change full credit. |
| What does C establish? | Use complete reversal as a positive control for learning direction. | A single signed factor represents both rules exactly. |
| What is the primary test? | In C★ move equal probability mass between readings 0 and 4. | Both changed readings justify repair even at a sure payoff of 0.885. |
| How long should regimes last? | Include both directions of C, C★ and D in one timing rule. | Slow changes in reliability also require time to become detectable. |
| What follows success? | Report the opportunity, its uncertainty and a proposed threshold for later learning. Stop for review. | The ideal observer knows the candidate laws in advance. |

The primary scientific question is whether the effect of the diagnostic can change differently for different readings in a way that matters for action. A positive result could justify a learning experiment. Causal evidence for retaining a second model requires a separate intervention.

## 2. Observation and decision rules

Use the [HCWM 3.44 protocol](https://github.com/CharithL/World-model/blob/24e707b0db1367b05df50e3b8305dcce6fe6e456/experiments/HCWM_32_314/study344/PLAN.md) and [count probabilities](https://github.com/CharithL/World-model/blob/24e707b0db1367b05df50e3b8305dcce6fe6e456/experiments/HCWM_32_314/study344/bounds/records.csv). Fresh faults independently affect downstream arithmetic or the upstream source with equal probability. A fault lasts one decision. The relationship between diagnostic and fault may persist for many decisions.

Let H and L be binomial laws with eight trials and disagreement probabilities 0.42 and 0.18 respectively. Write G = (H + L)/2. The ordinary probability that arithmetic is faulty given count k is p₀(k) = H(k)/(H(k) + L(k)).

1. Show only the disagreement count K. Record both repair forecasts, a forced location judgment and confidence before revealing the sure payment or the feedback assignment.
2. Independently on 25% of trials in expectation, force a random repair by fair coin and disclose its identity and binary outcome.
3. Otherwise let the observer choose either repair or abstention. Keep that outcome and the running score hidden. All observers see the same randomized evidence. Hide cell, regime, underlying count before transformation, fault, change time and random seeds.
4. For posterior fault probability p, arithmetic and source repairs earn expected tokens 0.83 + 0.08p and 0.83 + 0.08(1 − p). Abstention earns s = 0.875 in the main comparison. Abstain on a tie. Charge 0.002 token on every trial.

Score 100 times mean net tokens over all decisions, including randomized trials. Also give free-choice and changed-period scores. Use the true regime's conditional reward for scoring chosen actions. Only observed randomized outcomes update the filter. A free action cannot change future evidence, so maximizing immediate expected payoff is optimal here. A later study in which choices determine feedback must value future information.

## 3. Use a strong simple explanation

For each action a and count k let q₀(k,a) be its ordinary success probability. Give C1 the following predictive family.

**qᵣ(k,a) = 0.87 + r × [q₀(k,a) − 0.87], with −1 ≤ r ≤ 1.**

Allow r to change with past evidence. Commit one value for all counts before the next reading. A separate factor fitted to each count would already be a flexible table. The sign indicates direction and the magnitude indicates reliability. Also report a nonnegative version to quantify the cost of forbidding inversion.

| Hidden cell | Generating law | What the simple family can represent |
|---|---|---|
| A | Ordinary throughout | r = 1 |
| B | Both stages resampled. Under either fault K follows Binomial(8, 0.4488). | r = 0 for repair forecasts. The histogram differs from G. |
| C | Switch between original and reversed laws, with returns. | r = 1 and −1 |
| D | Switch between original and replacing the count half the time by an independent draw from G. | r = 1 and 0.5 |
| E | Draw a fresh fair sign independently on every decision. | r = 0 conditional on the observable evidence |
| C★ | Switch between original and a partial change involving counts 0 and 4. | No single r represents the changed pattern. |

**Why C★ is different.** In the ordinary rule, both 0 and 1 favor repairing the source. Under the proposed partial change, 0 favors arithmetic while 1 still favors the source. A positive r keeps both preferences, a negative r reverses both and zero removes both. Allowing selective abstention still leaves potentially profitable repairs unused. A small table of count-specific choices could solve the task. Keep that comparator in the later study.

## 4. Choose the partial change before execution

The supplied review covers all 36 unordered pairs of nine counts. Use the following design criterion after reviewing the table. Require two changed preferences, require both new repairs to beat the sure option at 0.885, then maximize the balanced advantage at the primary 0.875 price. This is design selection based on known laws. The chosen pair is fixed for the proposed run.

| Pair | Balanced ceiling above global reversal with selective distrust, points | Smaller gain over 0.875, tokens | Both new actions beat 0.885? |
|---|---:|---:|---|
| 1 ↔ 3 | 0.21031 | 0.00655 | No |
| 1 ↔ 4, v2 | 0.15539 | 0.00538 | No |
| 0 ↔ 5 | 0.12138 | 0.00908 | No |
| **0 ↔ 4, proposed** | **0.18559** | **0.01559** | **Yes** |

The 1 ↔ 3 swap has the largest ceiling at the primary price. The 0 ↔ 4 swap is the only pair in the supplied table that reverses two preferences and clears the higher price at both. It increases the v2 ceiling by about 19.4%. The 0.885 price informed this choice and must be identified as a design check in any report.

**Construction.** Set m = min(G(0), G(4)). Change 0 to 4 with probability m/G(0) and 4 to 0 with probability m/G(4). Keep all other readings. Here G(0) ≈ 0.108610 and G(4) ≈ 0.139859. All original zeros move to 4, while only a fraction of original fours move to 0. Moving equal mass preserves G. A deterministic exchange of the two labels would change their frequencies.

| Observed K | Ordinary probability of arithmetic fault | Changed probability | Best changed repair | Expected tokens before fee | Margin over 0.885 |
|---|---:|---:|---|---:|---:|
| 0 | 0.05896 | 0.88123 | Arithmetic | 0.900498 | 0.015498 |
| 4 | 0.88123 | 0.24268 | Source | 0.890586 | 0.005586 |

The second posterior follows by mixing the incoming zeros with the fours that remain. At 0.895 the optimal action at 4 becomes abstention. That is a useful calibration check. Verify count masses and preference changes in exact rational arithmetic before any online evaluation. Do not substitute a different pair after inspecting the results.

## 5. Feasibility comparisons and acceptance criteria

Give the restricted benchmarks advance knowledge of the regime. This makes them favorable to simple explanations. Also report equivalent online baselines receiving only the shared observations.

- **Selective distrust** may use the original preferred repair or abstain at each count, whichever truly pays more.
- **Global reversal with selective distrust** first chooses the better of the two global directions for the regime, then keeps the option to abstain separately for every reading. This covers the actions available to any one signed factor and permits extra discretion over abstention.
- **Full rule knowledge** chooses freely between both repairs and abstention for each count. Its score is the upper bound.

For each comparison define U as the full-knowledge advantage over the indicated restricted benchmark, averaged over a balanced lifetime and including the randomized trials. Use the supplied values as checks on the proposed exact enumeration.

| Comparison | Expected U in points | Role |
|---|---:|---|
| C against always abstaining on free trials | 1.31747 | Overall opportunity |
| C against perfect detection and selective distrust | 0.65873 | Value of learning direction |
| C against a known global sign with selective distrust | 0 | Required sanity check |
| C★ against global reversal with selective distrust | 0.18559 | Main opportunity beyond one sign |

For C★ the corresponding changed-period advantage is about 0.37119 points. Check both global directions explicitly. If keeping the ordinary direction wins, the balanced ceiling equals 100 × 0.75 × 0.5 times the sum, over counts 0 and 4, of G(k) times the better changed repair's margin over 0.875. This ceiling is approximately 14.1% of C’s full gain over static abstention, or 28.2% of C’s gain over selective distrust.

**Online observer.** Give the Bayesian observer equal priors on the six cells and equal starting odds for both regimes of each switching cell. Supply the candidate laws and switching hazard. Update the joint probabilities of cell and regime using only information available by that decision. No backward smoothing. Report a second observer told the cell but kept blind to the current regime.

**Gate.** Preserve the two v2 statistical comparisons. C uses selective distrust as a positive control. C★ uses global reversal with selective distrust as the substantive comparison. In each independently paired lifetime compute Δ as the online observer’s score minus its regime-informed benchmark’s score. The privileged baseline can detect the change for free. Compare with the same-information baselines to diagnose any failure.

For each claim require positive U and a positive lower confidence bound for mean Δ. Require the interval half-width to be at most one quarter of the positive mean estimate. Use 2,048 independent paired lifetimes per cell with one fixed analysis and two-sided 97.5% Student intervals over paired lifetime differences. This provides Bonferroni protection across both comparisons under the interval assumptions. A wide interval is inconclusive. If a claim passes, record half its estimated Δ as a future learning target. Neither the ceiling nor half the ceiling is a measured learning target.

Report the two claims separately. C alone cannot justify a claim about learning beyond a sign. No automatic progression to training is permitted by this design.

## 6. Timing and compute budget

For both directions of C, C★ and D, calculate the expected Bernoulli log likelihood ratio under the true law versus the competing law, averaging over G and randomized repairs. Multiply by 1/4 for information per decision. The diagnostic alone contributes zero information about regime in these three cells. Use natural logarithms. The time scale log(20)/I describes evidence accumulation from equal prior odds under a fixed alternative. Actual switch detection also depends on prior odds and the hazard.

| Cell | Approximate decisions per log(20) of expected evidence | Status |
|---|---:|---|
| C | 1,065 either way | Supplied v2 check |
| C★ with 1 ↔ 4 | 3,594 and 3,618 | Historical figures for the retired swap |
| C★ with 0 ↔ 4 | Less than 12,800 both ways | Conservative bound below. Calculate both rates in the published study. |
| D | 16,713 and 16,939 | Supplied v2 check. The slower direction sets the schedule. |

**Why the new swap cannot set a longer time.** At count 0 alone the success probability moves by 0.08 × (0.881225 − 0.058955) ≈ 0.06578 for either repair in absolute value. Bernoulli relative entropy in natural units is at least twice the squared probability difference in either direction. This follows because its second derivative in the first argument is 1/[p(1 − p)] ≥ 4 and its value and slope vanish at equality. Hence the contribution of this count alone is at least approximately 0.25 × 0.10861 × 2 × 0.06578² ≈ 0.000235 nats per decision. It exceeds D’s slower rate of about 0.000177. All other contributions are nonnegative.

**Schedule.** Let T be the maximum time scale over the six directions. Stop on any zero rate. Use one common mean length M = max(32, ceil(8T/2,048)) blocks for all switching cells. At each block boundary switch with probability 1/M. Use the same total horizon in every cell. Retain short periods and lifetimes with no return. Verify the unrounded inputs before running the lifetime calculation.

| Budget item | Revision 3 |
|---|---:|
| Mean regime length | 67 blocks × 2,048 = 137,216 decisions |
| Lifetime | 536 blocks = 1,097,728 decisions |
| Total lifetimes | 6 × 2,048 = 12,288 |
| Decisions in one full evaluation | 13,488,881,664 |
| Randomized feedback decisions in expectation | 3,372,220,416 |
| Decisions including one complete replay | 26,977,763,328 |

The 32-block floor applied under the v2 timing rule. Including D gives 16,939/256 ≈ 66.17, rounded up to 67. The new workload is about 2.09 times v2. Eight mean durations do not guarantee exactly eight regimes in any lifetime.

**Runtime estimate before publication.** The review environment exposes nine logical CPUs. Aggregate throughput is unmeasured. The estimates below divide the planned workload by hypothetical sustained throughput across all workers, with all scoring and observer updates included in that rate. They exclude setup, publication and file verification.

| Effective decisions per second | One evaluation | Evaluation and replay |
|---:|---:|---:|
| 500,000 | 7 h 30 min | 14 h 59 min |
| 1 million | 3 h 45 min | 7 h 30 min |
| 2 million | 1 h 52 min | 3 h 45 min |
| 5 million | 45 min | 1 h 30 min |

After publication and remote verification, first check correctness on small fixed examples and measure end-to-end speed on disjoint timing streams. Do not inspect primary effects or adjust the pair, horizon, gates or sample size using those streams. Stream aggregate results per lifetime, retain seed and replay information, and checkpoint complete batches. Storing just one eight-byte quantity per decision would require 100.5 GiB per run. Within-block predictions must never use future outcomes.

## 7. Checks required for interpretation

1. Enumerate the complete count laws. Verify equal G in A, C, D, E and C★. Without feedback, a balanced initial regime cannot be identified from count histories in C, D or C★. Unchanged readings can still identify the current fault in C★.
2. Verify that B and E force chance expected fault localization even given the allowed past. Confirm that an otherwise identical external service leaves ownership unidentifiable. Keep stage localization and ownership distinct.
3. Match the joint law of count, randomized action and binary outcome for E against a 50/50 mixture of C’s regimes, and for weakened D against a 75/25 ordinary/reversed mixture. These are single-observation checks. Temporal persistence remains informative. Keep weighting out of the primary scores.
4. For each transition direction report the empirical time for the cell-informed filter to reach 20:1 odds for the correct regime, starting odds, false alarms, misses and right censoring at the next switch or lifetime end. Also report the cell-blind observer. Report an unresolved median when appropriate.
5. Score free decisions at 0.865, 0.875, 0.885 and 0.895. Reserve 0.869, 0.873 and 0.879 from future learner development. Report reward lost against the online ideal, calibration by price, Brier scores, coverage and forced-choice accuracy. Commit forecasts before the sure payment is shown.
6. In any later learning study, first refit signed reliability and check existing models. Compare new candidate tables with a single adaptive table, a count-specific choice rule and a memory-matched overwrite learner. Test retrieval with intact memory, sham deletion, targeted deletion, equal-size random deletion of other eligible memory and disabled retrieval. Do not supply the learner with the changed counts or a prewritten alternative map.

**Review and publication order.** This document proposes 3.45A only. After approval, push the protocol and calculation code to hcwm-23 and verify the remote revision before executing any study code, including timing tests. Preserve outputs, failed checks and replay evidence. Stop for a feasibility report and a separate decision on further work.

**Source record.** This revision uses the supplied HCWM-3.45A-feasibility-review-v2.md, hcwm345A_v2_check.csv and hcwm345A_v2_cstar_swaps.csv, plus the pinned 3.44 sources linked above. The new online scores, detection delays, confidence intervals and measured runtime are pending.

