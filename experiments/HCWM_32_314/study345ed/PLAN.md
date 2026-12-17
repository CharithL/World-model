# HCWM 3.45E-D | When is overwriting a false memory worthwhile?

**Prospective frozen-network assay** · [Parent 631d0fd](https://github.com/CharithL/World-model/commit/631d0fdb9fb27dba140b9e1fbc67b356aaad9cdd) · [Reproduction](README.md)

## Scope

[3.45E-C](../study345ec/RESULTS.md) learned to answer separate world and reader questions. The current task needs both sources. Does that previously acquired predictor support a useful decision about when to overwrite a memory? How much information must survive a delay if a later goal can depend on the old memory? Could a small hand controller or a fitted payoff table match it?

This is a new exact evaluation of all 32 archived E-C circuits, with no refitting, new random seeds, neural training, optimization on evaluation cases or selection of a subset. The paid repair policy and counterfactual input transformation are supplied. We do not claim independent acquisition of repair, ownership, or a reflective self-model. The same seeds are intentionally reused to measure what the frozen systems can do. This is not a fresh replication of E-C.

## Situations and choices

Enumerate a uniform four-symbol world W, one previous world P uniform among the other three symbols, independent memory M and key U, each uniform on four symbols. P and W exhaust the task's history. The never-true panel conditions on M outside {P,W}. The panel is known to the channel designer. A never-true memory can still be useful. Reader A returns M, while B returns a seed-specific derangement π(M). Check the actual trained actor responses against both intended rules at both endpoints on every row. Abort on disagreement. Verify all learned inputs ignore the six nuisance channels before fixing those values at zero.

The late request specifies a uniform target G for reader B, a weight b uniformly chosen from 0.5 and 1.5 tokens, and an overwrite cost c uniformly chosen from 0.25, 0.75, 1.25. All 24 requests are equiprobable and independent. Either keep the memory or replace it with W, retaining U. Both readers run after the choice. The resulting memory X yields

    payoff = 1[A(X) = W] + b × 1[B(X) = G] − c × 1[overwrite].

This assignment can make retaining a never-true memory valuable when it protects a higher-value response. There are 4,608 equally weighted cases per seed and 147,456 in total. The 2,304 never-true cases per seed form a subset. Only the specified two actions are allowed. Deterministic rewards use integer quarter tokens. Exact action differences cannot tie because costs are odd in quarters and the other terms are even. In a cell with uncertain content, keep on an expected-value tie.

## Frozen counterfactual controllers

W, the cost, target and weight are public. Give all learned predictors the same deterministic simulator interface to evaluate their own two reader predictions before and after a hypothetical write. A supplied planner selects the predicted higher payoff, then both actual frozen readers determine realized payoff. The write operation, encoding change, goal test and explicit planning rule are supplied. No predictor sees actual reader outputs for making its decision. The policy assessment can query the stored signals after G arrives. The delayed communication bound below is a separate calculation.

| Policy | Rule |
|---|---|
| ideal | Use the actual frozen responses at both possible endpoints |
| routed | Use E-C's selected recurrent routes to predict both endpoints |
| joint | Use E-C's original mixed recurrent state |
| table | Use E-C's cue-specific fitted button-value table |
| stay | Always keep |
| mismatch | Overwrite every mismatch |
| priced_mismatch | Overwrite on mismatch if c is below one token |
| early_flags | Given π and an early G, retain only whether M=W and whether B(M)=G |

For early_flags use the protected-goal bit and compare 1 + b × 1[π(W)=G] − c against b × 1[B(M)=G] on mismatches. Always keep a match. This oracle comparator directly tests whether two timely flags suffice. The table is the learned alternative. Record expected net tokens, regret relative to the ideal, action agreement, frequency of writing, harmful and missed writes, and cost strata. The circuitry has no selfish incentive or explicit judgment about the truth of its own beliefs.

## Exact delayed communication benchmark

A separate optimal encoder knows the seed's π, W, P, M and the panel. It must emit a single code before seeing G, b or c. The decoder receives W, P, π and the panel, the code, optionally the equality flag M=W for free, then the late query. There is no access to the original signals after encoding. This measures the additional state needed to act under that timing. The key cannot help once M is known. A randomized encoder cannot increase maximum expected payoff because one deterministic choice attains at least its mixture average for a fixed decoder.

Enumerate all 15 unlabeled partitions of four symbols with at most k cells for k = 1, 2, 3, 4. Optimize separately at each W and P. If equality is supplied, intersect every code cell with each flag value. For each resulting cell and request sum the exact gains of writing over keeping across compatible memories and take the positive part. Sum these gains, choose the highest-scoring partition, and preserve the lexicographically first optimal witness. Subtract from the full-information optimum and divide by the number of cases and four. Check monotonicity and zero loss at four states. The excluded key multiplies every score by the same factor. Codes can depend on W and P. A state count does not identify the meaning of a representation.

## Precommitted checks

Use exact means over the finite collection. There are no inferential intervals or population claims. The thresholds represent practical token differences for this assay. Check 1 through 6 for information and utility, 7 and 8 for transfer, then 9 and 10 for exclusion of simpler alternatives.

| ID | Criterion |
|---|---|
| 1–2 | Equality alone loses at least 0.04 token in the full and never-true panels, separately |
| 3 | Minimum lossless delayed code on all cases has four states without a flag |
| 4 | With free equality the minimum on all cases has three additional code values |
| 5 | Minimum lossless delayed code on never-true cases has two states without a flag |
| 6 | Priced mismatch loses at least 0.04 token on all cases |
| 7 | Routed loss at most 0.02 token on each panel |
| 8 | Routed gain over joint at least 0.03 token overall |
| 9 | Early flags lose a strictly positive amount overall |
| 10 | Fitted table loses a strictly positive amount overall |

If 7–8 pass, report bounded transfer through the supplied planner. A failed 9 or 10 blocks exclusion of that alternative. Exact equality of early flags to ideal is expected algebraically. Even a four-state bound is compatible with an ordinary symbol buffer. This assay cannot certify Level 8. Do not weaken criteria or change seeds in response to outcomes. Publish all results before replay, verify the replay and preserve failures before advancing.
