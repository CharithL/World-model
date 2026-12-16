# HCWM 3.45C | Data and interpretation

## Units

One natural row is one lifetime. A probe life has 16 paired rows on a shared future. Cell IDs 0–8 are A, B, C, D, E, Cstar, T1, T2, T3. A batch comprises 1,024 decisions. Event timestamps count completed batches from life start. An absent event has time −1. The legacy discovery delay is in decisions. All monetary results use 100 times mean conditional expected net tokens per decision. A single point equals 0.01 token. Mask bit k is an opaque symbol index within that life, never a global reading identity. The evaluator’s target in A–E is a bookkeeping pair with no true local change.

## Deterministic outputs

| Output | Purpose |
|---|---|
| tests.csv | Ordered 35 endpoints. Each has sample size, mean or single proportion, sample SD, adjusted bound, side, threshold, decision, ordinary 95% limits and indicator of a single proportion. |
| groups.csv | Individual numbers passed, failed and inconclusive for each of the six claims. A group requires all its tests. |
| natural.csv | Per-cell, per-method whole-life scores, reference, gains, wrong-map creation, legacy discovery, edit, retrieval and four additive gain contributions. |
| cohorts.csv | Initial-error, initial-success, ordinary-promotion and no-promotion strata. Includes observed postcommit opportunity and median time among hits only. |
| probes.csv | Per-cell, per-intervention, per-method rates over the controlled futures, with gain relative to locked. |
| forks.csv | First-edit event count, available location redirects, exposure and mean paired effects. Compare edit displacements. |
| coverage.csv | Rate of initial mistakes and corrected fraction over all lives, plus conditional correction and any-edit rates. |
| records/*.csv.xz | 108 natural and 16 probe compressed CSV batches. Every file contains one header and 128 independent lifetimes. |
| raw.sha256 | Original batch digests. Reconstruct by decompressing matching records to batches/ with the .xz suffix removed. |
| manifest.sha256 | Hashes of all compressed parts, summary tables, checks, input SHA and raw digest list. Timing and binary files are excluded. |

## Natural records

The common columns include cell, life, target mask, birth (end of common promotion batch), altered (that batch’s true regime), initial membership, reference score, first altered onset and duration. Onset −1 indicates no altered period. After the common columns, prefix each field with locked, recheck, refit or direct.

- gain is whole-life gain. early and delay are 3.45B first-altered-period diagnostics. durable means four consecutive scored batches active with a fixed learned membership version. In controls this is a false durable creation.
- adds, drops, proposals, rejected and expired are event counts. Refit writes directly without proposals. Direct has no rejection or expiry. reuse counts switches of the two stored maps. final_mask is the terminal learned set even if currently inactive.
- npost, postgain, active and exact_steps cover the truncated postcommit window. No exposure contributes zero. hit and behavior are the first four-batch successes, recorded at completion relative to promotion. stable requires an exact hit and a correct stored set after the last update of the horizon. end_exact records the latter component. A never-promoted life has no follow-up.
- edited means any structural write during the whole life. first_edit, k, first_add, old, new, closer, screen and validation describe the first write. closer means a strict fall in Hamming distance to the true mask. For a simultaneous refit use the two masks. Single-location and evidence fields are placeholders for refit. Interpret zeros in absent events using the corresponding event flags.
- ordinary_other, ordinary_pair, altered_other and altered_pair use the full-life denominator and add to gain. Pair membership is a scoring label only.
- The unprefixed final fields refer to L7’s first-edit clones in partial cells. fork_n is the number of future batches. matched means another location was available for the same operation, not that its magnitude matched. other is the redirected index. fork_sham and fork_random are edited-minus-counterfactual gains. Use fork_random only when matched equals 1. displacement and other_displacement are absolute changes to the involved estimates.

## Probe records

case is clean, omission, intrusion or misplaced. missing and intruder record the selected positions shared across conditions. initial and final_mask are membership flags before and after the 128 batches. hit and behavior use the same four-batch definitions as the natural panel. retained requires a hit plus correct terminal membership. edited, adds, drops, first_edit, first_closer and active describe the path. gain uses the global restricted reference, not the locked learner.

A blank estimate means no eligible observations, or a statistic that does not apply. Do not treat an absence of natural errors as 100% successful correction. Eligibility, clean-state damage and unconditional utility are separate checks.
