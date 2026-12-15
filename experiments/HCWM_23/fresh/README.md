# How the HCWM 2.3 networks performed on new lives

[Original study](../README.md) · [Supplementary plan](PLAN.md) · [Survival summary](results/summary.csv) · [Signal rankings](results/ranking_summary.csv) · [Output checksums](results/outputs.sha256)

**The survival benefit held up on 32,768 new simulated lives.** The original networks lived about nine steps longer when given the selected observation. Both expansion conditions improved on their two-input baseline for every one of the 32 checkpoint sets.

## Survival with the original weights

No new training or feature selection entered these runs. Each saved network set faced 1,024 new lives, each capped at 96 steps. The four conditions shared the same draws, giving 131,072 policy runs. The direct-delay Bayesian policy averaged 62.01 steps.

| Information available | Steps survived | Gain over shared core, 95% interval | Switching net | Matched net |
|---|---:|---:|---:|---:|
| Existing A and B reveal delay | 61.36 | — | 44.70 | 1.86 |
| Added X reveals delay | 60.05 | +8.84 [8.51, 9.20] | 42.53 | 1.83 |
| A and added X together reveal delay | 60.21 | +9.01 [8.73, 9.30] | 42.46 | 1.71 |
| No delay information, shared core | 51.21 | — | −0.13 | 0.00 |

The shared core has identical weights and inputs to the unexpanded baseline in both X conditions. The A,B condition uses its own informative inputs. Scores in net points give the percentage of correct choices minus the percentage of opposite choices, balanced across the two faults. Chance is zero. Discrimination remained weak on tightly matched histories.

Intervals use paired bootstrap resampling of the 32 checkpoint means. The additional lives test the same trained weights under new random draws from the same simulator. The original report's confirmation estimates used 16 checkpoints. See [all checkpoint means](results/lives.csv).

## Exploratory test of a misleading observation

A second simulation used independent screening histories. We tested whether the diagnostic could identify a noisy new cue when offered an alternative that summarized earlier mistakes. The learner already had those mistakes in its history. Both ranking rules saw the same A,B context and candidate values. The residual rule subtracted predicted mistake probability before scoring. The count rule scored raw mistakes.

| Query condition | Residual ranked X first | Counts ranked X first | X also cleared the residual threshold |
|---|---:|---:|---:|
| Original joint cue X | 32/32 | 32/32 | 32/32 |
| Noisy X | 32/32 | 31/32 | 29/32 |
| Noisy X and clipped past mistake count | 32/32 | 0/32 | 29/32 |
| Noisy X and shuffled count | 32/32 | 1/32 | 29/32 |
| Noisy X and frequency-balanced history summary | 31/32 | 0/32 | 29/32 |

With only a past mistake count and noise, no candidate cleared the residual threshold in any of 32 sets. These are ranking and screening results. No network was refitted in response to these rankings. This test cannot attribute the survival difference above to one ranking rule.

**The shuffled control exposed a limitation of the count rule.** It chose the shuffled alternative 31 times out of 32, even when the link to specific past mistakes had been broken. Its score shrinks cell estimates by adding eight to each denominator and centers over four levels with equal weights. Uneven frequencies can therefore affect the score even for uninformative streams. The frequency-balanced history control still favored residuals. A comparison with a frequency-adjusted count rule and full validation would clarify how much of the difference comes from the learned predictor. See [all individual rankings](results/ranking.csv).

## Reproduction

The [protocol and code](https://github.com/CharithL/World-model/commit/8207da5c7ae54cdc469abb7369ecce4832585867) were published and verified before execution. Five workers produced the results and three workers reproduced all files byte for byte. The input checksums, saved weights and reference lifespans passed their checks. From the parent HCWM_23 directory with a fresh output directory, use

```bash
JOBS=4 bash fresh/run.sh fresh/replay
(cd fresh/replay && sha256sum -c ../results/outputs.sha256)
```
