# HCWM 3.37 | Does testing memory separately change which stage the agent protects?

[3.36](https://github.com/CharithL/World-model/commit/1365a51e2fa69c1b6cc4beaafd943ef8f366c903) left a structural ambiguity. The same corruption could occur before storage or in storage. Here we introduce a paid way to route a known packet around the input sensor and test whether that opportunity improves subsequent repair decisions. This study makes a new route available by design. It tests learned use of that opportunity. No prior fitted models are used.

## Mechanism and pairing

Each short lifetime draws two independent fair rate flags. Storage and the external sensor independently flip each transmitted bit with probabilities .02 or .38 according to their flags. Each rate is stable within a lifetime and flips are independent events. The initial packet consists of six known zeros and six known ones, each passing through sensor then storage. The observed summary is the number of received ones for each transmitted sign. Both single-high conditions have the same combined error probability. With storage error m and sensor error e this is m+e−2me. All ordinary observations are invariant to exchanging m and e.

The agent may stop or pay .025 token to send four zeros and four ones through one of two paths. Path one writes directly into storage. Path two repeats the ordinary route. Only the selected packet is observed. A supplied generator provides the known inputs. The agent decides whether and where to test. The model learns packet statistics without any label for source, error, correct action or controller. It gets two counts per packet, the chosen route and the price. The route identifier is an action. No fault flags, true rates, mismatch tally, warning or controller score enters the learned mixture.

After the optional test the agent can use the original pathway or pay .05 to replace one stage for the final reference with a backup that flips with probability .04. It may protect storage or replace the sensor. The terminal steering trial uses the one-axis sign plant. The reference is a fair sign S sent through the selected chain. Motion is a separate clean S XOR actuator sign. The fixed command bit is reference XOR motion XOR goal. A sign-correct displacement pays one token, with independent .04 feedback inversion. All decisions precede the terminal realization. Net value subtracts both prices.

Test 4,096 quartets of all four rate pairs per seed per panel. Share physical draws across each quartet and interchange the stage-specific random draws for the two single-high cases. Require equal initial evidence, equal ordinary follow-up evidence and equal uncorrected commands and outcomes. Swapping which stage is protected must exchange realized tokens in this pair. In a negative control route both packets through sensor and storage, while retaining the two distinct available repairs. Now both single-high cases give identical evidence regardless of probe. Require exact zero repair selectivity under matched probes. The control removes information before the repair choice. Terminal outcomes from a repair cannot inform a further decision within that lifetime.

## Before training

Enumerate all 49 history summaries and 25 follow-up summaries for each route. Use the known rates only for ideal-observer calculations. Check normalization, mean recovery, equality of the two protections before probing and symmetry in the negative control. Compare the ideal value with free route choice against an ideal restricted to skip or pay for the ordinary route. Stop before training if the primary gain is ≤.01 token or any assertion fails. Save half the ideal gain as the primary minimum effect before fitting. Prices 0, .025 and .12 are applied to the packet, leaving repair price fixed.

## Training and comparison

Train 40 independent fits i = 0…39 on 65,536 lifetimes each from stream 5510000+i. Give the learners data from one uniformly selected probe and one uniformly selected terminal decision per lifetime, with only its realized token. The payoff of omitting the probe can be learned by ignoring the packet under randomized training actions. Testing or omitting the packet has no physical effect on future faults.

Fit a mixture of four components to observations only. Learn separate Bernoulli probabilities for each transmitted sign on each of the three packet types. Use 60 EM steps with .5 smoothing per binary outcome and one per prior count, from four starts 5520000+10i+j for j = 0…3. Select by training likelihood, keeping every fit. Estimate the payoff per action by ridge regression on posterior component weights (penalty 1, predictions per component clipped to the token range). Plan by summing over possible packet outcomes and maximizing expected return after costs. Ties prefer stop, internal, ordinary, and for the final action leave unchanged, protect storage, replace sensor.

Two table controls use identical training observations and the same planning procedure. One estimates payoffs directly by raw count pair, the other pools according to the explicit number of mismatches. Both learn the response and repair rule. There is no fixed mismatch cutoff. Use one pseudocount per binary outcome for pre-test action values, .1 per possible packet for its conditional frequency and shrink post-test action values by eight observations at the associated pre-test action value.

Freeze parameters and use streams 5530000+100p+i for p = 0,1,2. Evaluate base, transferred (.08,.30) and the two-ordinary-route control (alias) on separate draws. Evaluate the correctly informed ideal in each. Compare access to ordinary probes only, no probe, always buying the internal probe and an independent permutation of the learned probe assignments over all lifetimes, preserving cost and using each recipient's own response. Require exact reproduction by a passive copy of the readout given the same transcript. Exchange post-test component probabilities across the matched single-high pair, reapply the unchanged readout and leave nonbuyers alone. Include all cases in this comparison, even when the action stays unchanged.

## Stopping and decisions

Use paired seed differences, one-sided t tests at .05 and nominal 95% two-sided intervals plus percentile resampling of 40 seeds 10,000 times with stream 5550000. Primary is active net gain over the same fitted model restricted to skip or the ordinary probe at price .025, above the half-ideal threshold. Gate the following eight secondary tests on the primary and Holm-adjust them as one family.

1. Positive net gain over no probe.
2. Repair selectivity above .50. Use half the sum of the increase in storage protection on storage-high versus sensor-high and the increase in sensor replacement in the reverse comparison. Use all matched single-high cases.
3. Positive single-high net loss under matched state exchange.
4. Positive gain over the restricted policy after transfer.
5. Positive gain over randomly reassigned probes with identical packet expenditure.
6. Higher probe frequency when free than at .12.
7. Positive net gain over the direct count-pair table.
8. Positive net gain over the calibrated mismatch table.

All tests use the base setting and .025 except where specified. Functional success requires the primary, secondary 1–6, exact matched controls and byte replay. Comparative success also requires 7–8. Other contrasts are descriptive. Preserve every outcome and end this series at the complete replay, without modifying samples or thresholds to obtain a pass. Even a full pass tests a supplied opportunity for targeted diagnosis. A contextual inference strategy remains possible. Independent Level 9 cannot be established by this study.

## Reproduction

Follow the [workflow](../WORKFLOW.md) and [restart guide](README.md). From experiments/HCWM_32_314 verify `sha256sum -c study337/protocol.sha256` and run `JOBS=5 bash study337/run.sh study337/results` only after remote verification. See [dependencies](../requirements.txt).
