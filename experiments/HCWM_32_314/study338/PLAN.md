# HCWM 3.38 | Can an agent detect that its diagnostic action has stopped working?

Prospective continuation of [3.37](https://github.com/CharithL/World-model/commit/0caf37348081d87411fbb0a76dfa50f4aebddbfc). The earlier model paid for a memory test even when that route silently changed. Its lifetimes ended before feedback could affect the next decision. Here one individual makes 3,072 sequential decisions, with two candidate test routes and no change signal. Can observed outcomes guide the agent to stop paying, switch to another test and resume after restoration? Can it do so even if the test output by itself gives no evidence of the change?

## Environment and identification

Retain the [3.37 plant](../study337/world.py), ordinary packet, prices and steering rule. Each decision redraws two independent fair flags. Storage and external sensor errors are independently high (.38) or low (.02) for that decision. Ordinary observations are six zeros and six ones sent through both stages, summarized by two received counts h. The agent can stop or pay .025 token to request four zeros and four ones through A or B. The resulting count pair is k. A live route bypasses the sensor. The agent can protect either storage or sensing for .05 by replacing that stage with a .04 error backup, or steer unassisted. Token feedback is inverted with probability .04. The physical command and equivalent XOR reduction must agree.

**Matched sham.** When a port is inactive, independently draw a new packet from the exact live packet distribution conditional on h, marginalizing over current fault flags. The sham is independent of the current faults and terminal outcomes given h. Thus P(k given h, route live) equals P(k given h, route inactive). There is no way to detect the change from packet statistics alone even with repeated sampling, because the current flags are fresh each time. An action's subsequent token can reveal whether the packet was predictive. The sham is constructed by the simulator. The agent receives no hidden flags, likelihoods of the true world, switches, stage numbers, timestamps or counterfactual payoffs.

**Five conditions** use common physical trials and exploration draws with independent policy states.

1. Matched, primary. Start with A live. In the middle two periods, B alone works or neither works, in either order equally often. Restore A at the end. Inactive routes give matched shams.
2. Original failure. A works in the first and final periods only. When it fails it passes through both sensor and memory as in 3.37. B always passes through both stages. This tests the original problem with a policy that may sample either route.
3. Transfer. Same as matched plus an unfamiliar action after the optional check. The agent can accept a guaranteed .72 token instead of steering. If accepted, no binary outcome is observed, and any purchase still costs .025. No retraining or changes to the updating rule.
4. Stationary. A is always live, B always gives a matched sham.
5. Null. Both routes always give matched shams. Prior evidence h still helps steering. Buying any test has zero information value.

The event labels in the saved stage tables refer to the matched schedule. In the original condition both middle intervals are outages. The stationary and null schedules are used only for matching time windows.

## Locked models, sampling and adaptation

Restore the 40 independent mixture and mismatch-table fits from the [3.37 archives](../study337/results) by seed i = 0…39. Neither the 3.37 evaluation trials nor their outcomes are reused. Each fit runs 64 fresh lifetimes per panel with separate state. Seed 5610000+i gives independent uniform integer jitter of ±120 decisions around boundaries 768, 1536 and 2304, with alternating middle order across replicas. Stream 5620000+i gives fresh physics, probes and choice randomization. All methods in a pair use the same actual or potential outcomes for the same actions. Only the outcome of an executed choice enters an update.

Use the saved learned probabilities of token receipt for each terminal action a with just h, denoted b, and after the memory-path packet, denoted f. Apply the latter forecast as a candidate to either route. Each starts with weight w = .5 for the packet forecast. Use the route with larger weight, breaking ties at random. Mix the forecasts as (1−w)b + wf. Compute the value of buying by averaging the best net terminal action after observing k over the learned packet distribution. Compare to stopping and charge the test price once. Round w to the nearest .01 only for decisions. The value is nondecreasing in w for a coherent model since the mean of f over k equals b and the maximum is convex. For the empirical count control the higher-weight choice remains a heuristic. On 6% of eligible decisions sample a random route instead. Eligibility means positive predicted gain at w = 1. This forced exploration is paid, and every such choice enters the reported scores.

After an actual purchase and binary outcome y, update only the selected route by the relative likelihood of the observed token under its two forecasts for the executed action. With L(p) = p if y = 1 and 1−p otherwise, set

$$
w' = w L(f) / [w L(f)+(1-w)L(b)].
$$

Every step, including skipped tests, apply .998w′ + .001 to both weights, using w′ = w if unchanged. This supplied forgetting rule allows reconsideration. All other weights are frozen. This is an engineered competition between two forecasts, with the active and history-only possibilities supplied in advance. There is no explicit schedule model. The test asks whether unlabelled feedback lets the agent adapt its own test use. It cannot show that the organism invented its own diagnostics or discovered this learning rule.

## Opportunity calculation and controls

Before evaluation enumerate the 49 ordinary and 25 optional count pairs using the known plant. Verify independent reconstruction of the joint law, probability masses, recovery of the pre-test forecast and zero value for an inactive test. Calculate V(w), optimal expected net reward from an option live with probability w. In the primary design a policy knowing the current routing can earn .75 V(1) + .25 V(0), averaging over random phase lengths. An optimal policy with the current h but no history or clock knows A is live half the time and B one quarter. It earns V(.5), verifying that A weakly dominates B for every h. Compute the difference and write half to threshold.txt before evaluation. Stop if that difference is ≤.01 token, if the transfer opportunity is nonpositive, or on failed assertions. This is a comparison with perfect routing information, without a guarantee that an online agent can attain it.

- **Fixed mix** is the exact policy attaining V(.5) in expectation for matched and transfer. It uses the known physics. Elsewhere it is the same fixed policy, without an optimality claim. **Frozen** always trusts A when buying pays according to the archived mixture, with B omitted. **Never** uses the learned no-test terminal policy.
- **Count** uses the training-calibrated 3.37 mismatch table instead of the mixture for both forecasts and follows the same update and exploration procedure. **Direct** learns excess reward for each test without comparing token likelihoods. Start at .02 each. Use the higher positive estimate on eligible trials with the same random exploration. Use the full learned packet forecast after a purchase. Update the selected estimate at rate .04 toward realized net return minus the no-test predicted net value at h. Shrink both toward .02 by .002 each step.
- **No random** omits the 6% exploration but keeps forgetting. **Passive** receives the active transcript and independently reconstructs the same state and final actions. Require exact equality of choices and final state. It has no control over purchases. **Swap** exchanges the two pre-choice weights on each adaptive history and reapplies the decision rule with the same random draws. Use the resulting route's response and terminal reward. Require the same purchase indicator. This is a one-step intervention on the active history. It never alters later observations or learning.

## Outcomes and stopping rules

One point is .01 token. Score decisions after all costs including exploratory tests, transitions and the initial period. Pair differences across 40 seed means. The 64 replicas within each seed are repeated measurements. Use one-sided paired t tests at .05, nominal two-sided 95% t intervals and percentile checks with 10,000 bootstrap resamples of seeds (5630000). The **primary** is matched adaptive net minus fixed mix, above the precomputed half-gap threshold. Gate ten secondary tests on the primary, applying Holm correction to all ten.

1. Positive matched reward gain over frozen.
2. Matched outage purchase rate declines by more than .30 from the first 32 to final 192 decisions.
3. B purchases exceed .50 across all decisions in the last 192 with B live.
4. A purchases exceed .50 in the last 192 following restoration.
5. Positive matched net gain over the swapped state.
6. Positive gain over frozen in the original rerouting condition.
7. Positive gain over fixed mix on the safe-option transfer task.
8. Positive matched gain over direct.
9. Positive matched gain over count.
10. In the null condition, net reward equivalent to never buying within ±.005 token by two one-sided tests.

Functional success requires the primary, secondary 1–6, matched controls and a clean byte replay. Transfer, both competitor tests and null equivalence are separate claims. Report failures even if the primary gate fails. No retries to adjust hyperparameters or thresholds. Independent Level 9 remains a separate question.

For descriptive timing, align each matched change to its first 512 decisions. For each seed average choices across its 64 replicas in nonoverlapping 32-decision bins. Latency is the end of the first two consecutive bins with the relevant live port bought on over half the decisions, or with any purchase below .30 during the outage. Record unresolved cases as 544 with a censor flag. Report medians, quartiles and counts. These are sustained group response times, not individual detection timestamps.

## Restart

Use [the workflow](../WORKFLOW.md) and [restart guide](README.md). Verify the [inputs](protocol.sha256) and run `JOBS=5 bash study338/run.sh study338/results` from experiments/HCWM_32_314 only after the remote source check. Publish all results and verify before a clean replay.
