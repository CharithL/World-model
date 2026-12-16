# HCWM 3.37 | A paid memory test helped agents choose which stage to protect

[Prospective plan](PLAN.md) · [Exact calculation](results/audit.csv) · [Nine tests](results/criteria.csv) · [Methods](results/panels.csv) · [Condition breakdown](results/conditions.csv) · [Reproduction](RUN_LOG.md)

**When storage and sensor faults produced identical ordinary evidence, the agent used a separate test to target the less reliable stage in 90.57% of the matched cases.** The comparison includes cases where the agent skipped the test or chose no protection. With only the ordinary route available, the rate was 48.73%. The independent route added **4.49 net reward points** after costs, above the 2.25-point threshold. All 40 fits benefited. A clean replay matched all 18 files byte for byte.

The experiment supplied the test route. When we silently removed its independence, the learner kept paying for it and lost reward. The result establishes useful targeted checking under a specific architecture. **Independent Level 9 remains unverified.**

## What information did the test add?

In [3.36](../study336/README.md) the learner could direct checks to different channels. A corruption before storage and the same corruption during storage had identical observable consequences. In 3.37, ordinary known signals go through an external sensor and then memory. One stage flips 38% of bits, the other 2% in the matched cases. Exchanging those rates leaves exactly the same ordinary observations and unprotected outcome.

After twelve ordinary signals the agent can stop, pay to repeat the ordinary route or pay to write eight known bits directly into memory. The last route bypasses the sensor. Each packet costs 2.5 points. The agent can then spend five points to protect storage or replace the sensor on a new steering trial. It can leave both stages alone. A learned mixture predicts returns for these actions. No label identifies the unreliable stage. The training data expose only the packet and token for executed exploratory actions.

| Higher error rate | Bought the memory test | Protected storage | Replaced sensor | No protection |
| --- | ---: | ---: | ---: | ---: |
| Storage only | 97.29% | 85.09% | 12.39% | 2.52% |
| Sensor only | 97.29% | 1.42% | 96.06% | 2.52% |
| Both | 98.61% | 86.70% | 12.74% | 0.56% |
| Neither | 7.76% | 0.08% | 7.69% | 92.24% |

These are responses to **persistent error rates**. They do not identify individual flips. The first two rows have identical pre-test evidence and purchases. Their difference arises after the independent observation. The prespecified selectivity contrast was **83.67 percentage points** (nominal paired 95% interval 83.49 to 83.84). In the last two rows both rates are equal, so either protection has the same expected value.

**State intervention.** Exchange the inferred component probabilities between paired cases after the test and use the same action readout. Leave nonbuyers unchanged. Targeting the higher-risk stage fell from **90.57% to 6.91%**. Net reward on these matched cases fell from 80.37 to 54.95, a loss of 25.42 points (25.13 to 25.71). This shows that the inferred state affected the repair decision. It leaves open what interpretation the agent gives that state.

## Value of access, timing and learning

One point is .01 token after subtracting the costs of both choices. Scores below average all four rate pairs at the primary price. The exact ideal calculation set the primary target before fitting. The ideal score here is measured on the same evaluation draws as the other methods.

| Method | Net points | Targeted higher-risk stage in matched cases |
| --- | ---: | ---: |
| Ideal observer with known rates | 76.24 | 90.69% |
| Learned model | 76.23 | 90.57% |
| Passive copy with identical observations and readout | 76.23 | 90.57% |
| Learned mismatch table | 75.88 | 88.89% |
| Always pay for the memory test | 75.75 | 91.71% |
| Same purchases randomly reassigned | 74.80 | 81.10% |
| Direct table using raw count pairs | 74.23 | 78.12% |
| No test | 71.75 | 48.74% |
| Only ordinary tests available | 71.74 | 48.73% |

- **Access.** The gain over ordinary access was 4.49 points (4.37 to 4.60). The gain over no test was 4.48 (4.37 to 4.59). Repeating the ordinary route seldom paid at this price.
- **Timing.** Holding the total test expenditure fixed, directing the tests to particular cases added 1.43 points (1.38 to 1.48). Always testing improved targeting a little but lost 0.48 net points descriptively. The learner tested on almost every lifetime at zero cost, 75.24% at 2.5 points and none at 12 points. A passive copy given the exact observations and same readout took identical actions.
- **Learning.** The advantage over the direct table was 2.00 points (1.92 to 2.08). The advantage over the calibrated mismatch table was much smaller at 0.35 points (0.29 to 0.41). Both tables estimated payoffs and response frequencies from the same exploration. The mismatch table gets a useful summary by design. Unlike the fixed rule in 3.36, it learned its decisions without a specified cutoff.

The primary and all eight secondary tests passed. The inferential units are 40 independent training and evaluation seeds. Secondary tests were Holm-adjusted after the primary gate. See [paired effects](results/paired.csv), [nominal intervals and bootstrap checks](results/intervals.csv) and [all decisions](results/criteria.csv).

## When the test failed

| Deployment | Chose memory route | Targeted higher-risk stage | Net advantage over ordinary access |
| --- | ---: | ---: | ---: |
| Training rates of 2% and 38% | 75.24% | 90.57% | +4.49 |
| Changed rates of 8% and 30% | 85.40% | 76.19% | +0.55 |
| Both routes through the sensor | 75.30% | 48.77% | −1.87 |

The transfer gain remained positive (0.45 to 0.65 points). The opportunity itself shrank. Under the changed rates the ideal observer gained just 0.59 points from the extra route.

When both paths used the sensor, all paired cases produced identical evidence under either choice. The matched selectivity contrast was exactly zero by construction. The frozen policy still bought the supposed memory test and protected storage on 85.66% of the single-high cases, regardless of which stage was unreliable. The resulting loss was present in all 40 seeds. This negative result is descriptive. The test removed access without retraining and ended each lifetime after one payoff. It does not measure whether a learner could eventually notice the change.

## Limit and next question

The experimenter supplied the route, packet structure, protected alternatives, fixed steering law, four-component family and planning procedure. A simpler mismatch table came close. A latent context model that tracks reliability is sufficient to explain the observed behavior. The result supports learned use of a specific diagnostic action. It cannot establish independent discovery of a self-model.

A next study could silently change the meaning of a diagnostic action across an extended lifetime. Track whether the agent stops paying for an uninformative test, finds another useful action and resumes checking after restoration. Include a direct adaptive controller and compare evidence gathered autonomously with a passive copy. Require fresh data and a prospective stopping rule.
