# HCWM 3.29 | Predicting the next observed action improved controller tracking

[Plan](PLAN.md) · [Identity per seed](results/channels.csv) · [Choices](results/scores.csv) · [Intervals](results/summary.csv) · [Criteria](results/criteria.csv) · [Causality and gradient checks](results/audit.csv) · [Weights](results/models.zip) · [Execution](RUN_LOG.md)

**Without identity labels, the recurrent selector identified the controlling channel in 86.48% of fresh episodes.** The matched final-payoff fit reached 53.70%. Predicting the last historical response only reached 84.18%. The 32.77-point advantage over reward alone therefore depends largely on which learning signal is used. The extra fifteen prediction targets added 2.30 points [2.12, 2.47] over last-response prediction. The targets differ in both content and timing between the payoff and observation conditions.

## What the learner saw

At each step each controller supplied three pre-action scores. A shared decoder learned to estimate two responses from those scores. Before seeing the actual answer and check, the memory estimated how much to weight each controller using its previous state and the present command and movement. Only after the prediction did it observe what happened and update its state. The forecast loss used that observation. It never received the hidden identity or both bodies' actual output labels. At final evaluation, the decoder was discarded and the learned selector combined the same frozen option values as its controls.

## The learned state affected decisions

| Test | Controller accuracy | Nominal 95% interval |
|---|---:|---:|
| Predict every historical response | 86.48% | 85.84–87.12% |
| Predict only the last response | 84.18% | 83.58–84.79% |
| Learn only from final payoff | 53.70% | 53.38–54.03% |
| Reset before the last observation | 72.13% | 71.08–73.18% |
| Hide scores and outputs for four steps | 56.86% | 56.37–57.34% |
| Reset at the start of the same gap | 49.97% | 49.77–50.17% |
| Hide all action strengths | 50.05% | 49.75–50.34% |
| Swap the two streams of strengths | 13.48% | 12.85–14.11% |
| Transplant the final state from an opposite history | 13.53% | 12.82–14.23% |
| Transplant four steps before the query | 74.95% | 73.45–76.46% |
| Transplant a random state | 50.07% | 49.62–50.53% |
| Fixed eight-step counter | 84.54% | 84.24–84.83% |
| Bayesian filter with known laws | 92.25% | 91.93–92.58% |

The matched donor experienced the same commands, movements and scores while the actual channel and sensor polarity were both inverted. Transplanting its final recurrent state lowered identification by 72.95 points [71.81, 74.09]. Replacing only the hidden state while keeping the query fixed demonstrates a functional contribution of history. Four subsequent observations undid much of that effect. A simpler memory rule may also retain this information.

## Transfer to interventions

Accuracy when the two controllers would rank the interventions in opposite directions is a separate outcome.

| Output | Dense predictor | Reset | Fixed counter | Privileged filter |
|---|---:|---:|---:|---:|
| Majority answer | 66.89% | 61.00% | 68.34% | 70.05% |
| Parity answer | 61.67% | 54.84% | 63.81% | 64.68% |
| Majority check | 55.38% | 51.78% | 56.32% | 56.69% |
| Parity check | 55.54% | 52.95% | 55.87% | 56.83% |

All eight identity tests passed. Six of eight transfer tests passed. The lower bounds for majority and parity checking were 51.79% and 52.98%, below the 55% requirement. The fixed counter scored slightly higher on all four intervention outcomes despite lower overall channel identification. The identification and intervention tasks use different subsets and depend differently on confidence.

The result establishes learned short-term tracking in this architecture. The two anonymous channels, current action strengths, network structure and frozen value estimator are supplied. A sixteen-step memory is not evidence for a persistent sense of identity across lives. The next comparison should test a simple strategy of retaining the most recent informative observation with the very same learned score decoder.
