# HCWM 3.44 | Fitting and causal tests

[Exact design](PLAN.md) · [Gate and rational gap](bounds/gate.csv) · [Bound revision](https://github.com/CharithL/World-model/commit/9eeb76fa29dc7c88904eb3a5383644d3f048ec0f). All seven files of the exact stage reproduced before this protocol. Freeze this revision before any calibration. Compared with 3.43, all main comparisons have identical test access, and the target process is a signed contribution to inference.

## What is trained

Use independent seeds 3440000 through 3440039. Each fit draws a polarity for each of the three input features. Teach an ordinary linear classifier on the eight labeled clean triples by least squares on the full factorial design. The columns are orthogonal, so each coefficient is the mean signed feature times the answer. Require correct clean classification throughout. This is a supplied small model class with supervised teaching of the primary task. A noisy sign on the final multiply-add changes how it combines votes, before the threshold. All code paths must agree exactly with a flip on the corresponding incoming feature for identical paired one-pass noise.

For the monitor, generate 1,048,576 episodes per fit in blocks of 16,384. Simulate eight challenging triples with opposing first two votes. Cache the received cue and call the same learned classifier twice per challenge. A separate ordinary goal uses three independent votes and the same error rates. Uniformly randomize among no replacement, replacement of the accumulator operation and replacement of the upstream source. Save the counts of actual outcomes by disagreement count and chosen action. Expose no fault locations, corruption flags, unchosen outcomes or raw features to the monitor. The action meanings, disagreement count, challenge generator and late decision procedure are provided.

Center the nine-by-three matrix of empirical success estimates (half a pseudocount per binary outcome) under smoothed record frequencies. Fit a single scalar per count using the leading weighted singular direction as in 3.43. The only evidence supplied to the readout is this scalar. Select the location with the larger predicted repair payoff, breaking ties in favor of internal. For each late offer accept just when predicted benefit exceeds its price. Report diagnosis on both fault types equally. All net scores integrate the exact record probabilities, episode fee and expected reward for every fault and offer, without any evaluation feedback. Store all action maps and per-fit outcomes.

## Controls and interventions

- Apply the frozen cached policy unchanged to fresh, reversed and outsourced trials. Require exactly chance balanced diagnosis on fresh trials. Require that reversed accuracy plus intact accuracy equals one and that every outsourced score matches its cached counterpart. Use a separately expressed service computation in a paired simulation audit. Verify the ordered pair distributions and terminal law against the physical classifier by exhaustive enumeration. This tests equality of interfaces, without claiming that a second machine was used.
- Replace only the fitted state for three disagreements with that for four. The best exact three-message encoder merges these counts, and both favor the same fault. Recompute decisions and verify exactly the intended substitution. Clamp all states to zero separately.
- Fit a three-message baseline by maximizing estimated late reward over every partition in the exact table with the same data. Pool binary observations before smoothing by half per outcome. Weight the best predicted response for each group by observed frequencies. Keep a direct uncompressed table, a fixed four-group fitted control using 0–1, 2, 3 and 4–8 from the prior exact solution, and ideal controls for three and unrestricted messages. Their location estimates are supplementary. A direct two-choice diagnostic need not exceed a three-message classifier.
- Score the location and net outcomes separately. Verify that both exact controls reproduce the rational stage, that fitted three-message reward cannot exceed its ceiling, and no fitted decision exceeds the full optimum. Check selective accuracy at the per-fault level. Early storage of one action bit given the offer must reproduce the learned late policy.

## Decisions fixed in advance

Each seed contributes one independent mean. Tied estimates use the first index. Use the previous project method of one-sided t tests at .05 with nominal two-sided 95% intervals and strict inequality for constants. Primary is mean balanced cached accuracy over .70. Apply Holm to eight secondaries gated by primary success.

1. Internal-fault accuracy above .65.
2. External-fault accuracy above .65.
3. Net advantage over the same policy with fresh noise at both stages above zero.
4. Net advantage over the exact three-message ceiling above the frozen half-gap (0.000217106899585229 token).
5. Net loss under state substitution above the same half-gap.
6. Proportion of fits matching all six optimal actions at each of k = 1, 2, 3 and 4 above .70, jointly within fit.
7. Positive net advantage over the fitted three-message control.
8. Positive net advantage over the direct table.

Functional localization requires primary, 1–3, all invariants and replay. Evidence of additional decision-relevant states requires localization plus 4–6. Comparisons 7 and 8 stand separately. Both challenges are limited to this task. The externally identical service rules out an inference from successful localization to self-specificity. Preserve failures without retuning, report results and stop for review.

## Restart

Follow the [workflow](../WORKFLOW.md). From experiments/HCWM_32_314 with the locked Python environment, verify the GitHub commit and `sha256sum -c study344/protocol.sha256` then `JOBS=5 bash study344/run.sh study344/results` into a fresh directory. Save the source, parameters, seed and condition tables, all controls, invariants and output manifest. Push and verify the first outputs before replaying with three workers in a separate directory. If interrupted, keep completed seed files and logs. Check [CONTINUE](../CONTINUE.md).
