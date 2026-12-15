# HCWM counterfactual series | What can the controller predict about its own actions?

[Full code, weights and results](HCWM-Counterfactual-32-310.zip) · Verified 72 frozen output comparisons across 12 pairs.

**A model with access to recurrent state anticipated how interventions would change the controller's answer. A passive observer with the same information performed about as well.** A simple ranking of the current actions fails to explain the first result. A learned policy using the wider context remains a viable explanation. Independent Level 9 remains unresolved.

This is a parallel local investigation from the HCWM 3.1 checkpoints. Local labels 3.2–3.10 in the code refer only to this series, abbreviated CF below. The GitHub 3.2R–3.23 series is separate. These experiments were run before this archive was published. The embedded plans describe working criteria, some set after pilots, with no external preregistration. Each new test was informed by previous results. The same 24 controllers participated throughout. Do not treat successive tests as independent replications.

## The paired test

Save a controller just before it gives an answer. Offer two commands, each changing the signs of eight out of 32 recurrent units. The command labels are visible. Their wiring is randomly assigned and hidden from the learning algorithm. Both forks have the same prior observations, state and current preferences. Which command would make this controller give a particular answer or ask for more information? The learner must choose before seeing either future. Randomized training trials expose only one command outcome. At evaluation, execute both separately to score the choice.

Train on single-feature queries with no command, a single group of four units, or two groups from the same half of the eight groups. Test combinations across halves and two held-out tasks. The underlying trained bodies already know the tasks. The new component has never had intervention training on either. The preference control receives the original answer strength, relative action values, visible pattern, task information where available and command. The direct control gets internal state and learns conditional action values with the goal or price supplied early. A partner control learns another controller's behavior.

## What changed over the series

Values below are the average over 12 disjoint pairs in majority / parity order. Ordering scores count only pairs with different outcomes, with half credit for ties. The underlying tables include discordance rates, controls and nominal paired 95% intervals. The body pairs, rather than thousands of correlated trials, are the units for intervals.

| Local study | Test and result |
|---|---|
| CF 3.2 | A supervised predictor ordered future answers correctly 90.31% / 86.13% and checking decisions 82.32% / 78.78%. The preference control achieved 61.76% / 60.57% and 63.98% / 59.78%. Removing the connection between announced and executed commands brought both scores near 50%. Direct supervision makes this a capacity test. |
| CF 3.3 | A payoff based on the combination of answer and check allowed 88.31% / 83.45% and 81.68% / 79.03% ordering without event labels. An edit designed to alter only the answer failed to transfer consistently to a joint payoff. The reward still encodes both events. |
| CF 3.4 | Four exploratory edits on CF 3.3 networks tested joint coding. Selectivity was inconclusive on parity for one label-free rectified edit. See r33/j00 through j11. |
| CF 3.5 | The new controller learned from the cost of the submitted answer and information fee. At fee .20, cost per 100 decisions was 25.75 / 29.59 against random 27.47 / 30.72. Fee sensitivity ordered checking at 81.25% / 79.35%. An ordinary cost function can encode the same sensitivity. |
| CF 3.6–3.7 | For identical final remedies and errors, can a separate analyst recover a discarded answer? Linear readout reached 66.79% / 63.40%. An equal-budget nonlinear readout reached 72.43% / 68.97%. The parity result missed 70%. These are analyst readouts. |
| CF 3.8 | Sometimes checking was unavailable. When both commands would otherwise request the same remedy and give the same final answer, the agent chose the correct unaided answer 58.38% / 55.06% of the time. Both missed 70%. |
| CF 3.9 | Change the task to producing a randomly requested output, independent of correctness. With checking blocked, matched performance reached 85.68% / 84.15%. The preference control achieved 56.67% / 56.85%, and a direct conditional policy 84.66% / 82.57%. The advantage over the direct policy was inconclusive on majority. Swapping the estimated answer direction reduced performance by 6.47 / 7.12 percentage points. This exceeded the sham effect. |
| CF 3.9 stricter subset | Match predicted costs when access works across eleven fees within .05 RMS as well. Performance fell to 68.94% / 68.72%, below direct control at 74.97% / 73.56%. These are smaller subsets defined by the fitted model. |
| CF 3.10 | A detached learner trained on the same kind of logged telemetry and scalar costs. None of 24 parameter arrays were byte-identical to the original actor. The reason is unresolved. A subsequent behavioral comparison on the same matched trials gave 85.85% / 84.24% for the observer. Actor minus observer was −0.17 points [−0.69, +0.35] and −0.09 [−0.59, +0.42]. These intervals do not prove equivalence. |

CF 3.9 changed the objective. It did not fix the failure to find the correct answer in CF 3.8. Goal and realized binary cost can indirectly reveal the desired response. Access to internal states, a supplied pause, frozen bodies, candidate commands, reward structure and imposed timing are experimental assumptions. An observer receives the same state telemetry as the actor, so the last comparison cannot establish ownership. Neither forecast accuracy nor targeted edits establish a uniquely reflective algorithm.

## Reproduce

Use Linux with g++ 14, Python 3.12, NumPy, pandas and SciPy. Run from this directory. Verify the archive before changing it. The native compiler options and floating-point optimizations can affect exact results.

```bash
sha256sum -c manifest.sha256
JOBS=4 bash run.sh frozen
```

For full retraining use a separate copy and run 'JOBS=4 bash run.sh refit'. This regenerates the main analysis files in place. The original development pilots are retained only for reference. Frozen checks compare the five trained policy tables and the CF 3.9 motor test. Files named 0 through 11 denote controller pairs. Task 1 denotes majority and 2 parity. For r38 and r39, subset 0 includes all discordant signs, 1 requires matching the checked action and final outcome and 2 adds predicted cost proximity. In r310 each numbered CSV gives controller number, byte-identity flag and parameter bytes. The replay folder contains observer evaluations. Its strict subset is defined with its own curve. Use subset 1 for common cases. The matched actor and observer comparison is in r310/summary.csv.

Start with plan32.md, then plan33.md onward. For a future experiment, hide direct state access from a passive observer and manipulate what each agent could have observed. Require a learned state to predict selective failures, survive incentive reversals and beat an equally informed direct policy across new bodies. Keep failed comparisons in the record.
