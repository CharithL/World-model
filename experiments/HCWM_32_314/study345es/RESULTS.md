# HCWM 3.45E-S | Strong predictions, failed causal localization

**0 of 16 seeds passed all 12 primary requirements. The threshold was 12.** This is an exploratory failure. The [plan](PLAN.md), [decisions](results/decisions.csv), [measurements](results/metrics.csv), [interventions](results/interventions.csv), [control scores](results/scores.csv) and [reproduction record](RUN_LOG.md) are preserved.

On the 64 unseen readers per seed, mean accuracy across all seven answers together was 96.77%. The world and current answers were jointly correct in 98.13% of stale cases and 98.13% of never-true cases. The worst of six linear decoders averaged 99.94% across seeds. These are equal-seed summaries. Repeated cases within a seed are dependent.

| Criterion | Seeds passing out of 16 |
|---|---:|
| 1–7, each historical, behavioral, restricted-control and decoder check | 16 each |
| 8, input selectivity | 0 |
| 9, state transplant | 0 |
| 10, improvement over random projection | 0 |
| 11, necessity and specificity | 0 |
| 12, unaffected outputs preserved after ablation | 8 |
| All twelve | 0 |
| Separate reward control sufficient | 16 |
| Separate recurrent behavioral transfer | 16 |

The mean worst-case input preservation was 95.48% and its maximum was 97.88%, below 98%. Four seeds also missed external invariance. Changing latent coordinates cannot fix this independent input failure in a frozen network.

The memory intervention stands out. Among cases where the memory change changes current action, the mean donor-action match after a rank-three transplant was 28.42%. World and individual reader rows each averaged over 98% on their primary outputs. Removing the memory projection reduced original accuracy by 15.45 percentage points on average, only 1.23 points more than removing a random projection. A decoder can be accurate without its span being a causal write direction.

The structured reward regression reached 100% on all seven answers together, every full input edit and external stability. It exploits a bank-column prior and a supplied assembly rule. The recurrent network averaged 96.39% joint accuracy. The reader's weights and memory code are observable, and there is no feedback from forecast to reader. First-order sufficiency survives. No independent Level 8 evidence follows.

## Next diagnostic

Keep all E-S fits frozen. Separate overlap of fitted decoders from the geometry of input-induced changes and from errors already present with exact input changes. Compare matched-rank methods, including a joint projection that preserves other decoder scores, against random edits and true donor states. Treat a change of coordinates before the tanh as a privileged implementation check. Use all seeds, preserve E-S failures and keep any later confirmation independent.
