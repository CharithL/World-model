# HCWM 3.39 | Can the agent recognize how a diagnostic test changed?

Prospective continuation of [3.38](https://github.com/CharithL/World-model/commit/565a97df1d35a4bd7b5cb4e11f2388cd910b4383). The earlier two-forecast agent gained 0.80 points against a fixed strategy under matched shams, below the 1.03 target. When a disabled test actually repeated an ordinary reading it lost 0.39 points to frozen trust. The second setting also lacked a useful alternative test. Separate those factors and test the effect of adding a learned forecast for an ordinary repeat. Preserve the earlier policy unchanged and evaluate all methods on fresh schedules and outcomes.

## Four conditions with matched physics

Retain the [3.38 plant](../study338/design.py) and [costs](../study337/world.py). At each decision the agent observes a pair h of counts from twelve known bits passing through sensor and storage. Each stage independently has error rate .02 or .38 with equal probability, redrawn each decision. A test costs .025 token and returns a count pair k from eight bits. The agent can skip, buy A or buy B. It may pay .05 to protect either stage before steering. Feedback is the realized binary token with the original .04 inversion probability. Net reward subtracts both costs.

A working test goes through storage alone. Each inactive test in a given condition is either a **sham**, sampled independently of the current faults from the live law conditional on h, or a **repeat**, another transmission through sensor and storage. A repeat can carry information about overall error. The matched sham cannot. A always starts live, fails without warning during both middle periods and is restored in the final period. Cross the two types of inactive reading with whether B can serve as an alternative.

| Cell | Inactive reading | B during A's failure |
| --- | --- | --- |
| repeat_alone, primary | Ordinary repeat | Never live |
| repeat_alternate | Ordinary repeat | Live in one middle period |
| sham_alone | Matched sham | Never live |
| sham_alternate | Matched sham | Live in one middle period |

B remains purchasable in every setting. The additional live period uses the same duration and position as the corresponding 3.38 comparison. It is first for half the lifetimes and second for the other half. Inactive B follows the cell's law throughout the lifetime, including initial operation and restoration. The packet type factor therefore measures all consequences of that type, including information learned from B. The first and last rows reproduce the two original designs with fresh draws.

For each of 40 archived fits i = 0…39, use 64 new lifetimes of 3,072 decisions per cell. Use the old experience generator at i+100000, giving streams 5710000+i for schedules and 5720000+i for physics and exploration. Boundaries have uniform integer jitter ±120 around 768, 1536 and 2304. Share ordinary history, physical faults, potential payoffs, live responses, exploration and timing. Within each failure type only B's response during its designated middle period differs between the two alternatives. Verify matching and equal decisions before any change in B. No learner receives the cell, time, schedule, B availability, failure identity or counterfactual outcomes.

## Forecasts and actions

Use the [3.37 archives](../study337/results) without refitting. The archived mixture already predicts packet frequencies and terminal tokens for both a memory-only test and an ordinary repeat. Maintain three weights per route for the following candidates.

1. Live uses the learned memory-path packet distribution and its conditional payoff forecast.
2. Sham has the same packet distribution but uses the history-only payoff forecast.
3. Repeat uses the archived ordinary packet and conditional payoff forecasts.

Initial weights are (.50,.25,.25), preserving the earlier .50 live weight. The agent is supplied with these possibilities. It must infer their applicability from experience. It cannot independently invent a new mechanism in this design.

Let p(j,k) denote candidate j's probability of response k given h, and r(j,k,a) its expected gross token for terminal action a. For each route, sum over packets the maximum over terminal actions of the weighted joint return ∑ⱼ wⱼ p(j,k) [r(j,k,a) − fee(a)]. Subtract .025. Compare both route values with the best no-test value, choosing a random route on an inter-route tie and skipping at zero gain. Choose the maximizing terminal action for the observed packet. As in 3.38, force a uniformly random paid probe on 6% of decisions eligible under a fully trusted memory test. Use the same random draws for comparisons. For decisions only, round live and repeat weights to .01, cap repeat at the remaining mass and assign the rest to sham. Keep full precision for updates.

For the selected route only, multiply each weight by the likelihood of the purchased packet and the conditional likelihood of the token for the action actually taken. Normalize. Do not update from an unobserved packet or an unexecuted action. At each step, including skips, mix the resulting weights with their initial values at rate .002, retaining .998. For the passive check, feed the same purchases, observations and outcomes to a separate copy and require identical terminal choices and final weights.

## Comparisons

- Call the unmodified [3.38 controller](../study338/policy.py) on the four matched steering cells. Retain its adaptive two-forecast control, calibrated count variant, direct reward learner, variant without random probes, frozen trust in A and no-test policy. Only steering slots are evaluated. The old safe-action slot is isolated and excluded.
- Keep three forecasts and all decision rules but update across trials from token likelihood only or packet likelihood only. Both variants still condition the current repair on what was observed. Repeat the full three-forecast procedure with the 3.37 empirical mismatch tables in place of the learned mixture.
- On each full agent history exchange its weights on sham and repeat for both routes, retaining live weights, current evidence and randomization. Recompute the decision and use the chosen route's response. The exchange may alter expenditure. Score this one-step intervention without changing later actions. This checks whether separating inactive causes matters after fixing predicted live probability.

## Opportunity and primary test

Before evaluation sum all 49 ordinary and 25 optional count pairs under the known physics. Check normalization, prior recovery, identical live and sham packet laws and that a known inactive test cannot repay its price. Compute best expected returns with and without knowledge of which route is working. The informed observer knows the phase and cell but not current faults. The optimal fixed observer knows the cell, current h and long-run fractions, with no clock or historical outcomes. For the latter, integrate the joint response and token laws before maximizing the repair value. A is live half the time in expectation and B one quarter or zero. The gap measures the available value of routing information. Stop on failed assertions or a gap ≤.002 token in repeat_alone. Write half the repeat_alone gap to threshold.txt before testing any agent.

The **primary** comparison is the lifetime net reward of the three-forecast agent minus the locked adaptive two-forecast agent in repeat_alone, above this half-gap threshold. The gap is an external effect-size reference, not a bound on differences between learned agents. Include every decision and cost. One point equals .01 token.

Use paired means across the 40 fits. Each contains 64 matched lifetimes. Use one-sided paired t tests at .05, nominal two-sided 95% intervals and sensitivity intervals from 10,000 percentile bootstrap resamples of fits with seed 5730000. Gate the following ten tests on primary success and use Holm correction across all ten. Use repeat_alone and complete lifetimes unless specified.

1. Positive net gain over frozen trust.
2. Lower fraction of decisions buying either test during A's entire failure versus the locked adaptive agent.
3. Higher A use in the first 192 decisions following restoration versus the locked adaptive agent.
4. More than 75% correct top-weight predictions for A's actual state over the final 192 decisions of failure, averaging the four cells equally. Score all pre-choice histories including skips. The evaluator uses the highest of the three weights, ties in live, sham, repeat order.
5. Positive net gain over the token-only update.
6. Positive gain over packet-only updating in sham_alternate.
7. Positive net gain over direct reward tracking.
8. Positive net gain over the three-forecast calibrated count model.
9. Positive net gain over exchanging inactive weights.
10. Noninferiority to the two-forecast agent in sham_alternate with a margin of .0025 token.

Functional success requires the primary, tests 1–4, exact matched checks and byte replay. The other claims stand separately. Do not relax criteria, extend samples or retune after a failure. This is a test of forecast selection and control with supplied mechanisms. Independent Level 9 remains unverified.

## Descriptive diagnostics

Separate startup, failure and restoration scores. For the primary cell report response times for both agents using the first pair of successive 32-decision bins in which the fraction buying A falls below .30 after failure or rises above .50 following restoration. Average over each fit's 64 lifetimes, record the end of the second bin and flag unresolved responses after 512 as 544. These are group latencies. Measure spending on both routes separately from use of A.

For each adaptive agent calculate its advantage over frozen trust in each cell. Average the two paired effects of making B temporarily live. Also average the two paired effects of using a sham instead of a repeat. Verify that these two averages sum to the difference between the two historical settings on the new draws. Report the difference in backup effects as an interaction. Do not interpret this decomposition as a decomposition of the earlier comparison against a different baseline.

## Execution

Use the [workflow](../WORKFLOW.md) and [restart guide](README.md). From experiments/HCWM_32_314, after remote verification check `sha256sum -c study339/protocol.sha256` then `JOBS=5 bash study339/run.sh study339/results`. Publish all outcomes and check the branch before an independent clean worktree replay.
