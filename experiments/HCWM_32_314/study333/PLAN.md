# HCWM 3.33 | Does choosing when and how to check improve control?

Prospective protocol. Start from [3.32](https://github.com/CharithL/World-model/commit/14305ff46244dacadae05674ca797d17a6dd1046), which stopped the frozen selector series. This is a new simulation with no inherited controller, response decoder, scores, labels or learned maps. It tests the first closed-loop prerequisite of the proposed research programme. No possible result on its own would verify independent Level 9.

## Decision problem

One organism learns across repeated two-axis steering bouts. The goal is a target direction sign on each axis. A trial starts in a fresh local environment. The agent gets three standardized observations, chooses to commit immediately or purchase one additional two-axis reading conditioned on what it has seen, then commits to a motor command. This is one active sensing decision followed by one control decision. The commanded displacement determines the actual measurement or reward. The training tables persist across bouts. Latent body state and working traces reset on each bout.

On each axis the physical displacement is Δx = 1 + (−1)^b u. The positive constant is drift. The observed bit is the sign bit of Δx, exclusive-or with a fixed sensor orientation p and an independent error bit with probability n. The two initial body bits and two sensor bits are independent fair draws. An initial rest at u = 0 gives a sensor reference. Each of two memory copies of this same reading can independently flip with probability m after encoding. This is an explicit simulated memory buffer. The learned probability tables themselves are never corrupted. Observe a pulse of +2 on each axis, allow each actuator sign b to reverse with probability h, then observe another +2 pulse. The two memory reads and two pulse readings are presented in temporal order. Neither the original rest signal nor the disturbance flags are exposed.

The optional command on each axis is 0 or +2. The four possible joint probes are rest, move x, move y, move both. A purchase costs c once, including rest. A skip produces no new observation. The final command on each axis is −2 or +2. The agent earns a token if the resulting physical displacement is in that axis's goal direction, with the binary payoff independently inverted 4% of the time. The trial reward is the mean of the two tokens minus the purchase cost. The two delivered token outcomes are the only reinforcement. The learner never sees an unchosen outcome. The movement law is separable and the target is direction, without cumulative position or an obstacle course.

## Audit before learning

Motion by itself confounds a body reversal with a sensor reversal. Noiseless rest reads p and motion reads p XOR b. Verify that the 16 joint configurations give 4 distinct motion-only signatures and 16 joint signatures. Integrate all hidden body, sensor, change, trace and reading errors exactly for the two axes, with a uniform prior over the eight test blocks. For every pair of blocks, require a positive total variation distance above 10^−6 for at least one command. This tests population-level distinguishability. It cannot imply certainty about which disturbance occurred on a particular trial.

Use the same visible history, action space and optional feedback for the ideal observer. It knows the generative laws and rate prior, but never receives the actual block or any latent value. Marginalize over the shared rate block jointly across both axes. Check that each command gives the same prior history distribution. Enumerate the best conditional plan, the best fixed optional command (including skip) and the no-probe policy. Stop before training on an assertion failure, an observational equivalence across all actions, or a conditional planning gain of at most 10^−6 over the best fixed command at either cost.

## What the organism learns

- Pool experience across the two axes. Encode the four raw memory and motion bits reversibly as an integer. No matching rule or agreement feature is supplied to the learner. Learn empirical probabilities with one pseudocount for each binary result. Predict an optional measurement given this history and a chosen probe component, and predict the token given the history, optional action and response or skip, goal bit and final command. No counterfactual target or body label enters either table.
- Use the learned measurement probabilities to average the best subsequent token forecast over the two possible readings. Pick the joint probe that maximizes expected payoff after cost, or skip when the predicted improvement cannot pay for the probe. Commit using the best predicted motor command after the observation. Break ties toward skip, rest, then the positive final command. Axis factorization, the memory format and the planning algorithm are supplied assumptions. The associations between inputs, actions and consequences must be learned.
- For each of 40 independent seeds, collect four batches of 32,768 bouts at (h,m,n) = (.20,.16,.06) with uniform random goals. In batch one pick uniformly among the five optional actions. In later batches use the learned plan at cost .05 on 25% of trials, uniform exploration otherwise. Sample terminal commands uniformly to cover both directions. Update only from completed interactions after each batch. Log pre-update prediction errors. The independently trained passive observer gets forced uniform exploration throughout. Freeze all parameters for evaluation.
- Actor seeds 5110000+i, passive logs 5130000+i, evaluation draws 5150000+i, i = 0…39. The saved count tables suffice to reconstruct every decision, including estimates with pseudocounts. No model selection, retries for low scores or fitting on evaluation data.

## Evaluation and controls

Each seed has 4,096 fresh base trials with balanced goals, reused under every combination of h in {0,.40}, m in {0,.25}, n in {.025,.125}, and check cost in {.025,.12}. All rates and prices differ from the training values. Goals, noise uniforms and starting states are held fixed between arms. In a memory-only comparison all external observations and actuator changes are identical before the intervention. The agent is given its cost, observations and goal. It never receives the realized failure rates. These are held-out conditions within the same family of bodies. They do not test a new morphology.

| Arm | Decision rule |
| --- | --- |
| active | Learned conditional probe choice followed by the learned motor policy |
| yoked | Reassign the active probe schedule by a random nonzero cyclic shift within goal, rate block and cost. Recompute its physical response in the recipient's world. Same action counts, cost and motor policy |
| random | Independently permute purchase times within the same strata, drawing the kind uniformly. Same number of purchases |
| passive | Independent response learner receives exactly the active history, chosen probe and reading without choosing it |
| copy | Exact active transcript and same frozen motor policy, which must match the actor exactly |
| skip, always_rest, always_move | Same learned motor rule after a fixed sensing choice |
| direct | Cross-fitted estimates of immediate token return for each probe from the actor's own logs, with no model of the next reading. On each half retain uniform terminal actions matching a motor policy fitted on the other half, then pool. Same terminal policy at test |
| conflict | Recheck disagreeing memory copies by resting, otherwise repeat a disputed pulse. Skip if neither axis has a conflict. Use the same learned motor policy |
| recent | Same conflict check with a fixed sign rule combining the first memory copy and latest movement, updating the measured component |
| ideal | Exact conditional policy from the audit, with knowledge of the distribution |

The primary contrast isolates selection of evidence under an equal budget. Replaying the exact observation to the same decision rule must yield the same decision. That equality is a consistency check. The passive observer contrast tests how well an independently fitted observer can use the actor's evidence. The direct policy is a tabular competitor with the same raw observations. A stronger adaptive policy or a larger context model could do better.

## Inference and stopping

Use the mean realized net reward per seed, equally weighting eight blocks and two prices. The 40 independently trained actor and environment draws are the statistical units. Conditions, directions and repeated trials are paired within each seed. Report nominal paired t 95% intervals plus 10,000 seed bootstrap resamples with seed 5160000. With 40 seeds a paired standard deviation of .06 would give about .019 interval half-width. That is a precision illustration, not a pilot estimate.

1. Primary one-sided paired t test at .05 for active minus yoked net reward exceeding **.05 token per bout**, a five-point margin on the gross reward scale. A statistically positive gain smaller than that threshold fails the primary test.
2. Only if the primary passes, use Holm correction at .05 for five one-sided secondary tests against zero. These are active net gains over random, direct and conflict, the specificity contrast below, and improvement of provisional token Brier score over a fixed training reliability estimate. Preserve all estimates and thresholds regardless of the primary outcome.
3. Specificity is the change in rest minus movement rates when memory noise rises, plus the change in movement minus rest rates when reversal risk rises. Each rate counts the fraction of axes probed this way, with zero for skip. A positive contrast can result from a simple disagreement rule. It cannot demonstrate introspection.
4. Record provisional and post-probe forecasts before reward. Pair memory faults with clean traces. Compare one corrupted copy against two corrupted copies on the same axis. When both copies are reversed, the visible readings still agree. The pre-check error here tests for silent failures. These comparisons, costs, estimated regret against the ideal observer and all additional controls are descriptive. An identical visible history must give the same active plan and forecast.
5. If the primary misses, retain the failure and examine the ideal value of control before expanding. If simpler alternatives match or beat the learner, restrict claims to functional adaptive control. Even if every test passes, a learned representation of one's own inference would still require selective disruption and restoration with intact basic performance, transfer and tests of internal changes at matched evidence. Finish this study after verification and a separate replay.

## Reproduction

Use [the restart guide](README.md), [protocol hashes](protocol.sha256) and [GitHub workflow](../WORKFLOW.md). The parent study is context only. The simulation requires no pretrained inputs or archives.
