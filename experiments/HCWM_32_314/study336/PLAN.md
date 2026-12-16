# HCWM 3.36 | Can experience tell the agent which reading to recheck?

Prospective follow-up to [3.35](https://github.com/CharithL/World-model/commit/25f5fb0f369e2e5ea7df416e7fb6ca25f877b673). The previous strategy could use the prevailing sign of an environmental variable. Here all signs are fair. Do raw experience and consequences let a learner predict its risk of failure, and choose a suitable paid correction, when its stored reference becomes unreliable or its actuator changes? Can the agent locate the origin of a fault in its reference?

## Design

Isolate one axis of [3.33](../study333/world.py). Use a single stored bit for two copies with perfectly shared error. Every lifetime consists of 24 practice episodes followed by a fresh terminal episode. Draw two independent persistent rates, one for corruption of the stored reference and one for reversal of the actuator. Each independently takes .02 or .38 with equal probability. Errors themselves are new on every episode. The agent receives no warning, label, fault rates, counters, disagreement feature, controller predictions or inactive controller.

A fair sensor sign S and fair early actuator sign B produce a reference R = S XOR memory flip, and an initial motion sign M = S XOR B. The current actuator is B XOR reversal. Rest gives a fresh S. Positive motion gives S XOR current actuator. Each fresh reading has independent .04 noise. Equivalently, draw independent fair R,M and reconstruct S,B conditional on the flips, which permits exactly matching initial observations across interventions. Displacement is 1 plus the command (±2) times the signed current actuator. A fair goal specifies the desired displacement sign. Correct steering earns one token with .04 probability of inverting token receipt.

Each practice episode forces one new reading. Exactly 12 of each kind occur in shuffled order. The agent observes the tuple (R,M,kind,new reading) encoded as one of 16 raw symbols. On the terminal episode the agent selects skip, rest or motion before receiving any new reading. Either measurement costs .06 token. Secondary descriptive prices are .02 and .14. The fixed steering rule combines R XOR M XOR goal, substituting the paid reading for the corresponding old one if bought. Every policy uses this rule. Initial signs carry no information about rates, so the learned choice takes only past experience and price. There is no separate within-episode localization of an individual flip. Practice is passive, the terminal check is chosen, and steering is supplied.

## Feasibility and a limit

The evaluator can count mismatches between each type of new reading and its corresponding old reading. Given rate q, the mismatch probability is .04 + .92 q. Enumerate both binomial laws exactly and marginalize over the four rate pairs. Derive expected tokens for each decision by multiplying the three sign reliabilities of reference, motion and token feedback. Check probability masses, prior recovery, reversal symmetry and zero ideal advantage in the symmetric case. Stop before learning for failed assertions or an ideal net gain of .01 or less in the primary setting. Write half the ideal advantage to threshold.txt before fitting.

The baseline for this advantage redistributes the very same choices across the four rate pairs within each matched quartet, averaged over all permutations. It preserves the number and type of measurements, total price and current evidence. Its exact value is the price-adjusted prior return averaged with the policy's marginal choice frequencies. The advantage over this control isolates allocation. Also compare a learned policy with no historical information, since reallocating a bad action can beat random reassignment and still lose to a fixed choice.

**Non-identifiability check.** Move the reference flip to the initial rest sensor, immediately before a perfect memory write. Preserve the clean underlying physical frame and all draws. The stored R, motion M, all fresh responses, commands and token distributions are identical under either mechanism. Assert the coupled input identities. No statistic of these observations or policy over available actions can tell which side of the write carried the flip. The two channels can have distinct remedies even though the locus within the reference channel is unknowable.

## Estimation and controls

Use 40 independent fits, i = 0…39, with 16,384 exploratory lifetimes each from stream 5410000+i. Provide only the token for a uniformly assigned terminal choice. Fit an unsupervised mixture of four categorical sequence laws conditioned on practice measurement kind. This supplies the component count and conditional independence assumption. The component meanings, probabilities and relative payoffs must be learned. Count raw symbol frequencies for the likelihood. Run 36 EM iterations with .5 smoothing on categorical counts and one on mixture counts for each of three initializations 5420000+10i+j, j = 0,1,2. Select by training log likelihood only. Save all starts and traces. On new experience, update a vector of log weights one symbol at a time and normalize. Fit per-action ridge regression (penalty 1) on the resulting four probabilities for gross tokens.

Compare with a direct ridge predictor on the same empirical symbol frequencies and all quadratic products (penalty 3), a pooled empirical action mean ignoring history, an ideal known-rate observer, and three fixed choices. Clip all predictions to [0,1], subtract price and maximize, with ties ordered skip, rest, motion. Also test a simple explicit tally. When the larger of the two mismatch counts reaches three out of twelve, remeasure that kind, taking rest on ties. Otherwise skip. It uses a supplied comparison rule and no fitting. No method receives a privileged signal other than the specified analyst benchmarks.

Freeze fits for independent streams 5430000+100p+i for p = 0,1,2. Use base rates, transfer rates (.08,.30) and a symmetric control (.20,.20) respectively. Use 4,096 quartets per stream, sharing practice draws within a quartet except under the symmetric control where independent practice prevents a forced tie. Terminal observations, goal and feedback noise are matched. For the two single-high conditions, couple the fault uniforms by interchanging their roles so that the provisional command and realized skip token match exactly. Verify both. Apply each terminal action to the same physical draws for evaluation only.

Exchange the entire posterior with a donor from the preceding independent quartet (circular shift). Compare a donor from the same rate condition against that same set of donors with the two single-high conditions exchanged. Read out with unchanged weights, holding all current observations, goals and potential outcomes fixed. This measures use of inferred state. It cannot establish an explicit concept of self.

## Decision rules and stopping point

Use paired seed means at .06, one-sided paired t tests at .05, nominal two-sided 95% t intervals and percentile bootstrap intervals from 10,000 seed resamples (5450000). The **primary** test is whether base net advantage over reassignment exceeds the precomputed half-ideal threshold. Gate eight secondary tests on primary success and apply Holm correction across all eight.

1. Positive base net advantage over pooled.
2. Lower Brier score than pooled for the probability of missing a token without a check, over all base cases.
3. Positive selectivity in base, half the sum of the increase in rest checks for reference-high versus body-high and the increase in motion checks for body-high versus reference-high. These comparisons use the matched single-high cases.
4. Positive same-donor minus opposite-donor net payoff on those two conditions.
5. Positive net gain over reassignment after transfer.
6. Equivalence of symmetric gain to zero within ±.005 token using two one-sided tests.
7. Positive base net advantage over the direct reward predictor.
8. Positive base net advantage over the tally.

A satisfactory **functional** result requires the primary, secondary 1–6 and exact replay. The comparative claim additionally requires 7 and 8. Preserve all failures. Report other contrasts descriptively. One net point is .01 token. No post hoc seed or threshold extensions. Even a comparative pass leaves a simple contextual account and the sensor versus memory ambiguity. Independent Level 9 requires evidence beyond this design.

## Execution

From experiments/HCWM_32_314 after [GitHub verification](../WORKFLOW.md), check `sha256sum -c study336/protocol.sha256` and run `JOBS=5 bash study336/run.sh study336/results` using [requirements.txt](../requirements.txt). No external inputs or pretrained weights. Publish and verify the complete output before a separate replay. See [restart instructions](README.md).
