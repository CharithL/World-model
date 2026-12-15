# HCWM 3.30 | When the meaning of movement changes

[Protocol](PLAN.md) · [Identification by pair and fit](results/channels.csv) · [Decisions](results/scores.csv) · [Intervals](results/summary.csv) · [Criteria](results/criteria.csv) · [Execution](RUN_LOG.md)

**The frozen 3.29 network replicated its tracking result on fresh episodes. It did not adapt well when the sensor reversed more often than control changed.** Under familiar conditions it identified the active controller in 86.28% of cases. When the switch rates traded places it achieved 62.60%. An alternative that simply kept the last matching controller reached 82.91% in this second condition.

## What the simple rules remember

At each step the same trained decoder predicts what each body would answer and whether it would request a check. Sometimes only one body matches both observed outputs. One comparison remembers that body and whether command and movement agreed. It flips the remembered body if the agreement signal changes. Another comparison always keeps that last matching body. Neither rule needs earlier observations once a new match occurs.

| Frozen rule | Familiar identification | Exchanged identification | Familiar opposing choices | Exchanged opposing choices |
|---|---:|---:|---:|---:|
| Recurrent selector | 86.28% | 62.60% | 59.79% | 55.29% |
| Same network with hard channel choice | 86.28% | 62.60% | 61.10% | 55.29% |
| Reset before the last step | 72.28% | 61.77% | 54.81% | 54.63% |
| Reset before every decisive match | 81.64% | 63.77% | 57.04% | 55.20% |
| Last match, then follow movement changes | 83.07% | 62.85% | 59.80% | 55.48% |
| Keep the last matching body | 62.85% | 82.91% | 54.52% | 61.16% |
| Last match using the supplied exact action rule | 91.94% | 66.55% | 62.65% | 56.84% |
| Fixed eight-step counter | 84.36% | 57.40% | 60.65% | 53.93% |

Identification uses all episodes. Opposing choices average majority and parity answers and checking equally, conditional on opposite preferences in the two bodies. Hard channel choice uses the sign of the frozen network's output to select one channel outright. It was a descriptive control. The last two rows have the additional advantage of a supplied action decoder.

## Matched intervention

The original body switch probability was .25 per step and sensor polarity changed with probability .04. Exchanging the two series of changes preserved the commands, both streams of scores, movement observations, candidate interventions and original channel. Which body was active at the end changed on 49.99% of episodes. Only 5.68% had identical histories of realized outputs in the two conditions. All policies gave identical scores when the entire input history matched. These are paired variations of 65,536 fresh episodes with the same controllers.

## What survived

All four replication bounds passed. In familiar conditions the selector beat the last-match movement rule on identification by 3.21 points [2.04, 4.38] and the reset-at-match recurrent copy by 4.64 [3.87, 5.41]. Earlier evidence helped identification under the familiar switch rates. Its mean opposing-choice gain over the simple movement rule was −0.02 points [−0.51, 0.48]. In the exchanged condition the identification gain was −0.24 points [−0.75, 0.27] and the opposing-choice gain was −0.19 [−1.05, 0.67]. Keeping the last matching channel beat the network by 20.30 points [19.35, 21.26] on shifted identification.

Only two of the six stronger comparisons passed. The findings show learned use of several observations and sensitivity to the training regime. They do not establish that the network implements the same algorithm as the simpler rule. Nor do they establish independent reflective self-modelling. Each interval is nominal and uses eight body-pair means after averaging the four frozen fits. No controller or selector was trained on this evaluation.
