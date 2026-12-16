# HCWM 3.34 | Can a learned warning trigger a useful check of agreeing memories?

Prospective study following [3.33](https://github.com/CharithL/World-model/commit/4cf0c20b95beb0acb0b1bd0a677d770361c36070). An agreeing pair can be wrong in the same way. Does an agent learn from the consequences of its actions to check such a pair when a fallible, externally supplied signal predicts a storage fault? Does it still ignore useless warnings, learn the opposite relationship and beat a simpler direct payoff rule?

The study concerns learned use of a supplied reliability signal. Even a positive result leaves discovery of that signal, a learned representation of one's own inference and independent Level 9 open. Learning contextual priors and testing memory repair remain separate questions.

## Fixed world and observations

Keep [the 3.33 two-axis simulator](../study333/world.py). On each axis displacement is 1 + (−1)^b u. Rest measures the sign of positive drift in an unknown sensor frame. A +2 pulse measures actuator direction in that frame. Each trial starts with independent fair sensor and body signs and a fresh goal direction per axis. The two pulses straddle a possible actuator reversal with probability h. Each observed sign has independent noise probability n. A single optional check measures both axes and costs c once. Each component can be rest or +2. The alternative is to skip. Finally choose ±2 per axis. Each physical direction success earns a token with independent 4% outcome inversion. Net payoff is mean token reward minus the check cost, reported on a 100-point scale.

Take the two memory copies of the first rest reading. Independently flip each with probability .10. On each axis a common storage fault D of probability .15 also flips both copies. All these changes compose by XOR. A common flip can cancel a pair of independent flips. Do not equate D with the actual correctness of a memory. The agent gets only the two final memory bits, earlier and later motion readings, goal and cost, plus one signal bit C per axis in the cued conditions. It never receives D, the original stored reading, body or sensor labels, candidate predictions, other policies' outputs or unchosen rewards.

P(C=1 | D=1) and P(C=1 | D=0) are .80/.20 in the useful condition, .50/.50 when useless, and .20/.80 when reversed. The common cause is independent across axes. The warning is independent of sensory noise and the two separate flips conditional on D. Its interpretation must be learned. No label for the cue law is an input.

## Exact feasibility and decision margin

Run this audit before any fitting. The one-axis estimate from the earlier design discussion is not used as a decision threshold. The primary panel uses h=.20, n=.06 and c=.12 with fair sign priors. Define the primary comparator as an otherwise identical learner **trained and tested with shuffled cue pairs**. In each batch or test set draw a random permutation within each goal and use the previous trial on that cycle as donor. Each donor is distinct, preserving the empirical cue histogram and pair structure. The donor's world is independent of the recipient's conditional on goal. The exact ideal therefore observes a cue independent of the recipient with occurrence probability .15×.80 + .85×.20 = .29 for each axis. This is also checked against integrating out the cue.

Enumerate the joint masses of visible history, current actuator and hypothetical single-axis feedback, both by combining the 3.33 likelihoods and by direct latent-state enumeration. Check normalization, both constructions, a zero information gain under a useless cue and a zero expected gain from the cue when checking is prohibited. At each cost evaluate all five joint sensing decisions on the 32 × 32 histories. Average over possible check results and use the best motor decision for each. Axis independence given the panel, additive rewards and goal-sign symmetry make the factored calculation exact. Expected payoffs assume the true distribution and the same observations available to each policy.

Stop if an audit assertion fails or the primary ideal difference is ≤.0001 token. Otherwise record half that exact ideal difference in threshold.txt before learning. This fixed fraction is the minimum meaningful gain. The primary question is whether the learned gain exceeds that margin. No other price or panel can replace it.

## Training and controls

Forty independent seed sets i = 0…39. Use 5210000+i to generate four independent exploration batches of 65,536 bouts with random goals, uniform random optional action among five choices and uniform terminal motor commands. Share the same realized logs between fits. Use the [3.33 table learner](../study333/learner.py) with one pseudocount per binary outcome, pooling axes. Predict the optional reading given local history and action, and the realized token given local history, goal, optional reading and chosen motor action. Plan by maximizing the expected post-check payoff after cost. Two bits representing an agreement comparison are never provided. Without a cue there are 16 histories and with it 32. Tables are frozen for fresh tests.

- Valid, shuffled, blind, useless and reversed models fit the corresponding input histories. The blind model retains the unobservable 50/50 reference without a cue. Useless and reversed fits are separate learning conditions. Also present useless, reversed and shuffled cues to the original valid fit without relearning.
- Fit the direct probe policy from the identical valid-cue logs by cross-fitting terminal decisions on disjoint halves. On each held-out half keep uniformly sampled terminal actions that match the other half's motor policy. Estimate immediate payoff per local probe type and choose from these estimates. Use the same final steering rule as the valid model. No optional reading distribution is needed for this check choice.
- Compare both no-check policies, the 3.33 disagreement rule, and a memory-only rule that rests on both axes if any stored pair disagrees. Both rules use blind terminal decisions. Substitute the cued probe with blind steering and the blind probe with cued steering to separate the two ways to use the cue.
- Use 5220000+i for 16,384 fresh base trials per seed with balanced goals. Use 5230000+i for within-goal donor cycles. Reuse uniforms across base, quiet (h=0, n=.025) and volatile (h=.40, n=.125) panels at costs .025, .08, .12 and .18. Only the base panel at .12 is confirmatory. The lower prices test whether routine checking absorbs the signal's value.
- Measure errors and forecasts before and after a check. For an intervention, set only the first axis's cue to zero and one on the same trial. Keep agreeing copies with the same provisional first-axis motor command under either cue. Report retention and the unfiltered result. Measure how much the cue changes paid rest on that axis and its initial error forecast.
- For matched memory comparisons separate a common shock alone (D=1 and neither independent flip), two independent flips without D, cancellation of double flips, unchanged copies and disagreements. Split by warning. Hold the physical world, noise uniforms and independent flips fixed when eliminating D and regenerating its cue. Report Brier scores, actual missed-token rates, check frequencies and command changes. A provisional payoff is computed by the evaluator only.
- In a separate reversal experiment use 5240000+i for training and 5250000+i for evaluation. Fix marginal warning frequency at .50 by using conditional rates d in {.8,.5,.2} when D=1 and (.5−.15d)/.85 otherwise. All fits start with four batches at d=.8. Then retain the latest four batches while updating on zero through four batches of continued, useless or reversed evidence. Use identical physical logs and a fixed held-out probe set at the primary price. No switch flag is given. This behavioral adaptation test measures a supplied finite learning window. Report each step, including unchanged results and wrong-way transfer.

## Inference and reporting

Pair each contrast within seed. The unit is an independently trained seed with independent evaluation draws. The repeated conditions, axes and trials are not independent replications. Report paired t 95% intervals and 10,000 seed-level percentile bootstrap draws (5260000). The primary is a one-sided paired t test at .05 against the precommitted fraction of the ideal gain. Preserve the empirical gain if the threshold test fails.

If the primary passes, Holm-correct these six secondary tests as one family at .05. Use one-sided paired tests for directional claims and the larger of two one-sided p values for equivalence.

| Contrast | Prespecified criterion |
| --- | --- |
| Cue effect on rest, matched agreeing copies, valid | Above zero |
| Same effect, reversed | Below zero |
| Same effect, useless | Equivalent within ±3 percentage points |
| Post-check missed-token reduction versus blind on common-only axes | Above zero |
| Valid minus blind reward with checking prohibited | Equivalent within ±0.5 reward points |
| Net reward versus the direct rule | Above zero |

All other comparisons are descriptive. If the primary fails, all secondaries remain descriptive. Evidence that the cue changes choices establishes input dependence. A match by the direct rule leaves ordinary payoff learning as a competing explanation. Neither a high check rate alone nor a gain over a less informed policy establishes reflective monitoring. Follow [WORKFLOW.md](../WORKFLOW.md) and the [restart guide](README.md) for publication, preservation of failures and replay.
