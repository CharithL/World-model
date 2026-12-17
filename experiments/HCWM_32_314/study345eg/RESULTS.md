# HCWM 3.45E-G | A neural learner acquired causal probing and repair

**Thirteen criteria passed, six failed and one was inconclusive.** Across 32 fresh seeds, the active learner achieved 0.529901 token mean reward against the exact optimum of 0.529994. Mean regret was 0.000093 token, including 0.000072 on wholly withheld visible states. It used the probe result causally and transferred across paired source flips. A supplied equality table and generic one-bit causal rule were perfect, so Level 8 remains unresolved.

[Protocol](PLAN.md) · [All decisions](results/gates.csv) · [Per-seed policies](results/scores.csv) · [Parameters](results/weights/) · [Replay](RUN_LOG.md)

## Main comparison

| Policy | Reward | Regret | Held-out regret | Exact-optimal states | Source-flip final accuracy |
|---|---:|---:|---:|---:|---:|
| Active neural | **0.529901** | **0.000093** | **0.000072** | **99.62%** | **98.33%** |
| Passive neural | 0.367188 | 0.162807 | 0.162807 | 34.38% | 84.61% |
| Flat table | 0.502267 | 0.027727 | 0.110910 | 86.94% | 94.64% |
| Equality table | 0.529994 | 0 | 0 | 100.00% | 100.00% |
| Generic causal rule | 0.529994 | 0 | 0 | 100.00% | 100.00% |
| Content-only rule | 0.320313 | 0.209682 | 0.209682 | 26.34% | 81.25% |
| Always probe X | 0.484375 | 0.045619 | 0.045619 | 79.91% | 100.00% |

The learner exceeded passive reward by 0.162714 token and content-only reward by 0.209589. It also exceeded always probing by 0.045526, showing that the first network learned some value-of-information control rather than a fixed probe response.

## Causal use of the intervention result

The active policy chose its probe before the hidden source was revealed. The paired source intervention then changed the bit while holding W, X, Y, costs and network parameters fixed. Final-action accuracy across that flip averaged 98.33%, with seed means between 95.98% and 100%.

When the change bit was inverted before the second network, reward fell by 0.605678 to −0.075777. Replacing the bit with the null symbol lowered reward by 0.231367 to 0.298534. The null condition is outside the Q2 training support for a performed probe, so its magnitude cannot be interpreted as a calibrated information value. Both interventions establish behavioral dependence on the supplied bit.

## Imperfect price calibration

The optimal and learned probe rates were:

| Probe price | Exact optimal | Neural mean | Registered result |
|---:|---:|---:|---|
| 1/16 | 93.75% | 93.60% | Pass |
| 1/8 | 56.25% | 80.57% | Fail |
| 1/2 | 0% | 8.13% | Inconclusive |

Only one seed fell within the allowed band at price 1/8. At price 1/2, 18/32 seeds kept probing below 5%, while other seeds reached as high as 28.13%. This is a genuine calibration failure. Overall regret remains small because these mistakes concentrate on state-price boundaries and many actions have modest cost differences. The experiment did not tune or rerun the learner.

## Why Level 8 remains unresolved

The network learned a near-optimal causal policy from selected transitions and rewards. It generalized across states that were absent from training, substantially exceeded a direct table and reacted correctly when the causal connection flipped.

Four registered specificity tests failed because the compact alternatives were stronger.

- The equality-pattern table achieved the exact optimum on every seed.
- The generic rule needed only the probe's one-bit connection result and the task equations.
- The neural policy did not exceed either control.
- The one-bit rule had zero regret, contradicting the registered requirement that it be imperfect.

The design supplied equality flags, probe targets, reversible perturbation, a downstream change detector, action meanings and reward. It did not require the system to infer that the connected representation belonged to itself. The same algorithm can track an external service. This is learned causal source monitoring within a supplied architecture, not independently acquired reflective self-modelling.

## Next question

The current task reveals connection identity on every performed probe and uses it immediately. A more informative next stage would make the causal source persist across a block, change occasionally, and permit probes only on some trials or at meaningful cost. The learner would have to retain and update a belief about which source is operative, then use it on unprobed repair trials. Compare a recurrent learner with a last-probe bit, an exact Bayesian change-point tracker, a memoryless equality table and content-only controls. First compute the achievable advantage and the observation budget so the test does not reduce to always probing.
