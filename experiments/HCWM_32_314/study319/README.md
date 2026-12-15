# HCWM 3.19 | Repair using only the original warm-up

**All 28 engineering criteria passed on the original cases and all 28 passed again on fresh cases.** This repair needs a separate calibration for each controller. It uses the 8,192 ordinary warm-up observations per body that 3.16 already generated for score normalization. It needs no additional observations, and no target-task labels, neural weights or intervention outcomes during calibration.

[Published code and protocol before the run](https://github.com/CharithL/World-model/commit/3b857319570519db646f5016b281225cf2f21347) · [Plan](PLAN.md) · [Original replay](original/summary.csv) · [Fresh test](fresh/summary.csv) · [Router](router.py) · [Saved maps](maps.zip)

## What failed and what fixed it

The old monitor read an independently trained body's hidden units as though the units had the same meaning in both bodies. [3.17](../study317/README.md) isolated the cost of reordering coordinates and showed that predicting the familiar body's activations by linear regression did not fix real transfers. [3.18](../study318/README.md) showed that predicting the outputs of each body in its own coordinates worked. The simpler version made more accurate decisions in every comparison. We tested that version with less calibration here.

The new system fits a local map from each body's pre-response activity to its three ordinary scores. It applies the candidate sign inversion to a copy of that state and predicts the changed scores using the local map. For each channel it computes the value of acting compared with the outside payoff. The observed calibration movement determines which channel's value to use. No current test scores enter this new prediction. The original models remain intact.

| Decision | Task | Original 3.16 | Repair, same cases | Repair, fresh cases and 95% interval | First trial after a switch, fresh |
|---|---|---:|---:|---:|---:|
| Answer | Majority | 35.17% | 95.33% | 95.40% [94.23, 96.57] | 95.27% |
| Answer | Parity | 38.51% | 88.42% | 88.26% [85.63, 90.88] | 88.21% |
| Check | Majority | 45.22% | 89.74% | 90.05% [89.24, 90.86] | 90.02% |
| Check | Parity | 45.58% | 87.01% | 87.06% [84.91, 89.21] | 87.14% |

These are choice accuracies on conflicts where just one event differs and the partner controls the outcome. The switch column includes both switch directions. The task goal for the checking comparison equals the common answer, isolating the checking decision. The two directions are averaged within each pair. The independent units are 12 pairs, not the individual decisions. Intervals are nominal and unadjusted. Fresh cases use new stimuli and faults with the same 24 controllers and the same calibrated maps. They do not test unseen controllers.

## Evidence for specificity and remaining limitations

On fresh cases the wrong controller's map scored 25.42–42.50%. With correct maps, both possible routes were answered correctly together on 74.85–90.87% of conflicts. The 3.18 plain maps trained with more data and three calibration tasks reached 94.66–98.91% partner accuracy here. Calibration amount and task diversity changed together. Their separate effects remain unknown.

The repaired system was given a model per channel, the sign-change operation, movement-to-channel matching and the action payoff. This is a practical fix for calibrated switching. It does not demonstrate spontaneous learning of body identity, transfer to an uncalibrated body, or independent Level 9. It also does not resolve the earlier failed hidden-coordinate intervention tests.

## Reproduce or use the repair

From the parent experiment directory, run the following in a clean working copy with the dependencies installed.

```bash
bash study319/run.sh
(cd study319 && sha256sum -c outputs.sha256)
```

The script verifies the original control policies on the archived cases, including exact case and switch counts and a tolerance of 0.000002 on each specified seed metric. A separate rerun reproduced all six result CSVs and the 24-map archive byte for byte. See [fresh pairs](fresh/pairs.csv), [fresh seeds](fresh/seeds.csv), [original pairs](original/pairs.csv) and [original seeds](original/seeds.csv). Task 1 is majority and task 2 is parity.

For inference, load the matching maps with `study319.router.load_map`. Use `predicted_scores` with a batch of 32-unit sensory states and a same-shaped binary inversion mask. Pass the two score arrays in channel order to `decide` along with the first motor command, the realized movement, goal, price and outside value. The second command must be the negative of the first. Act on a positive margin. The smaller calibration uses `study319/maps.zip`. Use `study318/maps.zip` with the same router for the larger plain-map variant evaluated here. A new body requires its own map.
