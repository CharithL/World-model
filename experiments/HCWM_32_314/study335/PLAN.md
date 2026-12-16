# HCWM 3.35 | When context conflicts with agreeing memories

Prospective follow-up to [3.34](https://github.com/CharithL/World-model/commit/2767da22d7a2237eb0c8a4977abd232045859b2a). No trial-level warning, identity label, stored controller model or known sign frequency enters the learner. The question is whether learned environmental regularities improve decisions and increase costly checking when the two stored readings agree on an unexpected value. A related question is whether an agent misses errors that agree with its expectations.

## Two distinct sources of information

- **Label panel, primary.** Each axis gets its own fair context bit each trial. In one context the hidden sensor sign is zero with probability .80, in the other it is one with probability .80. Which context favors which sign reverses across alternating seeds. No mapping is supplied to the agent. Context has no effect on the probability of a memory fault.
- **Experience panel, secondary.** Hide the label completely. The favored sign starts uniformly and reverses independently with probability .03 per step per axis. Give the learner the count of ones among the first stored copies from the previous seven trials on that axis. These are actual earlier, potentially corrupt readings. No current or future bit contributes. Each trajectory starts with seven warm-up records. The fixed summary and window are supplied by the design. A benefit would establish use of recent experience, without establishing independent discovery of how to represent history.

## Physics and incentives

Use the two-axis [3.33 plant](../study333/world.py) and [3.34 decision routines](../study334/test.py). In each trial, displacement is 1 + (−1)^b u per axis. The sign bit of displacement is reported in the current sensor frame with .06 error probability. An initial rest gives a noisy reference, followed by two +2 pulses. Actuator b starts fair each trial and reverses between pulses with probability .20. The two copies of the initial reference each flip independently with probability .10. A shared disturbance on that axis additionally flips both with probability .10, using the design review's prior experiment setting. Test the .15 event rate from 3.34 separately. Both memory and sensory errors are independent of the context. The agent sees the two resulting copies and two motion readings, goal direction, price and its panel's feature. There is no reliability cue.

The agent may skip or pay once to collect a new two-axis measurement, choosing rest or movement independently per axis. It then steers with ±2 toward a binary goal per axis. A correct direction pays a token, with .04 chance of reversing the binary outcome. Net payoff equals mean tokens minus check cost. One reward point equals .01 of the gross range. Primary price .12. Additional prices .025, .08 and .18 are descriptive.

## Pre-training audit

Enumerate the distribution of the four visible bits, optional check result and hidden current actuator conditional on each sensor sign. Marginalizing over fair signs must reproduce the known 3.33 likelihood mixed over both shared fault states. For history, propagate the exact joint distribution of the count and the hidden context across seven transitions, accounting for sensor noise and both causes of memory flips. Verify the uniform marginal sign prior. For each panel and feature source, integrate the best response for all five sensing choices across the full joint distribution of both axes, paying once per joint observation. Known rates belong only to the ideal observer.

The shuffled comparator receives the feature from the independent other half of the batch, retaining the distribution, temporal dependence and goal pattern at evaluation. Verify the corresponding ideal payoff equals the context-blind optimum. The symmetric .50 setting must have zero ideal advantage. Stop on failed assertions or a primary ideal gain ≤.0001 token. Write half the base label panel's ideal net advantage over the shuffled panel at cost .12 to threshold.txt before training. Use that number as the primary minimum meaningful effect. No panel substitution or threshold revision after data collection.

## Training, controls and splits

Train 40 independent seed sets i = 0…39. Separate training streams are 5310000+i for labels and 5320000+i for history. Evaluate on 5330000+i and 5340000+i respectively. Each fit uses four batches of 65,536 exploratory trials with uniform random goals, sensing choices and final commands. Each batch contains two independent trajectories of equal length. Exchange their full features in the shuffled fit. The assignment never uses a future reading of the recipient trajectory. Use identical chosen commands and outcomes across the main comparisons. The symmetric control uses the same exogenous draws with an uninformative context and its own realized measurements.

The count learner pools axes and predicts the optional observation and the terminal payoff given only executed actions and observations. Use one pseudocount per binary outcome and a fixed one-step planner. Learn a conditional response policy without receiving the generative frequencies. Inspect fitted rest probabilities by averaging over training histories within each context or count. This diagnoses learned forecasts and cannot demonstrate a dedicated representation of a prior.

Freeze the learned parameters for 16,384 fresh trials in each panel with balanced goals. Use common exogenous draws across prices and variants. Compare full information with shuffled at both train and test, blind, shuffled only at test, a fixed disagreement heuristic, no checking with and without the feature, feature access only in probe selection or only in final steering, and a direct value learner. The direct learner uses two-fold cross-fitting on the same exploration logs, estimating future reward of a check from the cases where the uniform terminal action matched the other half's motor rule. Both methods use the same final steering function. All counts, including sparsely visited states, use the same smoothing. Report a separately trained symmetric control pair. Test the original frozen model also at .50, .65, .90 and .20 prior strength and increased shared-fault rate. A reversed mapping is an adverse transfer test, not a retraining condition.

## Matched decisions and errors

Holding both axes' current readings, the other axis's feature and both goals fixed, change only the first axis's context so that it favors the agreeing copies or the opposite sign. In the history-only condition set the preceding count to the corresponding extremes 0 and 7. Restrict the matched effect to agreeing cases with an unchanged initial motor choice. Report retention and the unfiltered result. Measure the difference in probability of a paid rest on that axis and in forecast error risk.

Separately stratify observed agreeing cases by whether the copies match the favored sign (label) or majority of past first copies (history). A wrong memory here means its agreed sign differs from the latent sensor orientation regardless of the cause. Report actual and predicted missed-token rates before and after checking, including skipped checks. The evaluator also reports the shared-fault subset with no separate flips. These are distinct from the matched feature intervention and from direct measurement of motor success.

## Prespecified inference and stop rule

Average within each seed. Use paired t 95% intervals and percentile sensitivity intervals with 10,000 seed resamples from 5350000. Trajectories and conditions within a seed are not independent replication units. The primary one-sided test at .05 asks whether the label panel's gain over shuffled labels exceeds the audited margin. If it passes, apply Holm correction at family alpha .05 to the nine secondary tests. Equivalence uses the larger one-sided p value. Keep all results if any comparison fails.

| Secondary claim | Threshold |
| --- | --- |
| True recent history improves net payoff over shuffled history | Above zero |
| Unexpected context increases checking with motor choice matched | Above zero |
| Unexpected history increases checking with motor choice matched | Above zero |
| On atypical wrong agreements, label use lowers final error versus blind | Above zero reduction |
| On typical wrong agreements, label use raises final error versus blind | Above zero increase |
| In a symmetric environment the label and shuffled versions are equivalent | Within ±0.5 reward points |
| In a symmetric environment the history and shuffled versions are equivalent | Within ±0.5 reward points |
| Label model outperforms direct payoff learning | Above zero |
| History model outperforms direct payoff learning | Above zero |

A satisfactory answer for experience-based checking requires the primary gate and all three relevant secondary results for history (gain, matched checking, symmetric equivalence) plus a verified replay. The two direct comparisons are separate tests of mechanism. A strong simpler account precludes inferring reflection from this behavior alone. An actual harm to typical errors is a cost, even if statistically confirmed. Report all other outcomes as descriptive. If a criterion fails, diagnose the failure without reusing the study number or changing the criterion. Independent Level 9 requires separate evidence of internal reliability monitoring.

[Restart guide](README.md) · [Protocol hashes](protocol.sha256) · [Workflow](../WORKFLOW.md)
