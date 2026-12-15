# HCWM 3.31 | Can one predictor adapt to a hidden change in feedback?

## Question

In [3.30](../study330/README.md) one rule won when a change in movement usually meant a different body was active. A different rule won when the sensor was more likely to have reversed. Can a single recurrent learner change its interpretation within one lifetime, using ordinary observed responses? Can it use that information to rank interventions? The test separates adaptation, tracking, decision transfer and superiority to a simple adaptive rule.

## Paired worlds

Generate 8,192 fresh lifetimes for each pair. A lifetime has 48 response steps numbered 0–47 and a final query at 48. Only the last 16 responses enter the frozen 3.26 value estimator, which was fitted on histories of that length. A command is a random sign. Movement equals that sign times the sign for body identity times the sign for sensor polarity. B means body switches are more frequent. S means sensor reversals are more frequent.

Train on the four original pairs from seeds 31101–31108, tasks 0, 3 and 4, with fast and slow flip probabilities .25 and .04. Start the regime at random and reverse it independently with probability .04 per transition. Train on 32,768 lifetimes. Neither a regime label nor a time index is an input.

For evaluation, pair 31109, 31111, …, 31123 respectively with 31112, 31114, …, 31124, 31110. These eight disjoint pairings are new. The 16 individual bodies have appeared in previous evaluation studies. Use majority and parity for queries, 4,096 each per pair, and the held-out within-group masks of 3.30. Test fast and slow rates of .32 and .025. Both rates and the change schedule are outside training.

Apply all four conditions BB, SS, BS and SB to every test lifetime. The first letter applies before transition K and the second from K onward. K is uniform on 16 through 28 inclusive. In BB and SS, K is a sham change. At each transition draw one independent fast and one slow bit. Assign one to the body and the other to the sensor. Exchange the assignment according to regime. Their XOR, every command, every movement, the two score streams and both candidate interventions remain fixed. Use a common uniform body bit at K−1 and solve for all earlier and later body bits using those increments. Initial polarity is independently randomized through the common agreement sequence. This construction preserves the marginal process in each world.

There are 65,536 test lifetimes and four paired variants of each. BS and BB have identical evidence through the prediction at K. BS and SS have identical evidence since K−1, including the final 16 responses. SB has the corresponding properties with B and S exchanged. Compare predictions under these constraints and check them in code.

## Learner and controls

Each of four fits uses its corresponding archived dense 3.29 decoder. The decoder maps each body's three scores to two continuous response forecasts. A new 16-unit recurrent state sees command times movement, the two realized response bits and the four decoder forecasts, plus their distinct pairwise products. A sigmoid gate interpolates between the old state and a tanh candidate. An affine readout of the previous state produces an intercept and a slope for the present agreement sign. Apply tanh to their signed sum. Use this soft weight to mix both forecasts before consuming the observed response. Minimize half the summed squared two-output error averaged across all times and examples. No route, alternative action label, regime, switch time, reward, intervention outcome or transition law enters training. Check prediction timing by altering all realized outputs from index 17 onward. Check one centered difference per parameter block in double precision at tolerance 1e-6.

Fit by backpropagation through 48 steps with Adam, 20 epochs, batches of 256, learning rate .003 decreasing linearly to .00045. Use the final epoch. During evaluation hold weights fixed. Only the state changes. Include the archived 3.29 selector over its usual 16 steps as a reference. Architectural, training and exposure differences preclude attributing any advantage over 3.29 to a single change.

- Follow and stay use the same decoder. If exactly one channel matches both observed response signs, save that channel and the current agreement sign. Follow reverses the saved channel when agreement changes. Stay keeps it. Both abstain until a unique match.
- Blend uses the same information. Start a scalar at zero. On each unique match multiply it by .8, adding +1 if only follow predicted that match and −1 if only stay did. Use the tanh of its pre-observation value to mix follow and stay. Include hard signs for both blend and the learned predictor.
- Filter is analyst-only. It knows both hazards, the exact response function and the equal prior over the four conditions. Marginalize over body, regime and whether a switch has occurred, integrating the uniform schedule. Never supply the realized condition, K or route. It is a reference for identification. The value estimator can still fail on decisions.
- Reset4 retains the last four observations. Twin transplants the terminal recurrent state induced by complementing both body and polarity throughout the history. Twin4 transplants that donor state four observations earlier and then processes the original four observations. Random uses a permuted terminal state. Keep the recipient's current evidence and value forecasts fixed.

## Recovery and decision rules

An informative observation is one at which the two bodies actually differ on at least one output. Use this definition only for scoring. Compare prediction at K with the first prediction just after the sixth such observation at or after K. Restrict both comparisons and their stable controls to the same eligible episodes. Report eligible counts and separate zero-through-eight event curves. Zero means the prediction at K. Each subsequent point is the next prediction after that event. The two switching directions receive equal weight.

For BS compare against SS. For SB compare against BB. The gap is stable accuracy minus switched accuracy at the same time. Gap closure is initial gap minus six-event gap. At K+3 the last four observed responses and all cues and scores match within each comparison. Measure changes in the sign and magnitude of the output and whether the history from the stable world improves accuracy. This test isolates older evidence. Time controls and common support guard against mistaking the changing subset of lifetimes for recovery.

Score body identification at the final query by sign, assigning one half to ties. For each of majority answer, majority check, parity answer and parity check, reuse the 3.25 two-incentive accuracy and 3.26 channel values. Report the subset where bodies rank two interventions oppositely and all cases where the active body distinguishes them. Average the four opposite-order outcomes equally for the macro score. The primary selector uses soft mixing. Hard choices are descriptive.

For each criterion, average the four fits and both switch directions within each pair before computing a nominal two-sided 95% t interval over the eight paired means (7 df). All listed lower bounds in a family must strictly exceed their thresholds. Report each failure. No multiplicity correction. The four decision families below are interpreted separately.

| Family | Required lower bounds |
| --- | --- |
| Adaptation | Positive initial stable gap, positive switched gain through six events, positive gap closure and positive stable advantage after four identical recent observations |
| Tracking | Switched endpoint above .70, positive gains over each fixed rule and reset4, twin loss above .10 and random minus twin above .05 |
| Beyond mixture | Positive gains over soft blend on switched final identification and opposite-order macro decisions |
| Transfer | Above .55 and above reset4 separately on all four switched opposite-order endpoints |

Full recovery is not implied by partial gap closure. Report the residual gap. A gain in controller identification alone cannot establish improved decisions. The two controllers, their scores, the decoder, agreement feature and value model are supplied. The simulator changes the source of apparent movement changes. The agent does not choose diagnostic commands. Even success on all 20 bounds would establish adaptive context use under this design, leaving independent Level 9 unresolved.

## Seeds and reproduction

Use zero-based pair indices 0–11. Simulator seeds are 1160000000 and 1170000000 plus pair. The order and path seeds are 4330000 and 4340000 plus pair. Initialization and shuffling use 4350000 and 4360000 plus fit index 0–3. The audit uses 4350100. Donors use 4370000 plus ten times pair plus fit. See [protocol.sha256](protocol.sha256) for all source, parameter and archive hashes and [restart instructions](README.md). From experiments/HCWM_32_314, after publishing and verifying the source, run the following.

```bash
JOBS=4 EVAL_JOBS=2 bash study331/run.sh study331/results
```
