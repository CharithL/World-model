# HCWM 3.16 | Transfer failed when the controller changed

The frozen monitor performed better on its own training controller than on a separately trained partner. **It failed 22 of 24 criteria.** The two passes concerned low collateral effects from check edits that also had almost no intended effect. This experiment provides no evidence that an integrated reflective self-model independently emerged.

[Code and plan published before execution](https://github.com/CharithL/World-model/commit/b397cba078806a9e27b84d314421c6b7e2b3c910) · [Protocol](PLAN.md) · [Results with intervals](summary.csv) · [Pair data](pairs.csv) · [Individual monitors](seeds.csv)

## What the scores mean

On each selected case, exactly one event differed between the two controllers. The monitor saw a calibration movement identifying the controlling channel. It had to decide whether to act or take a fixed outside payoff before the disturbance was applied. Accuracy measures that choice, conditional on a conflict. The frozen monitors received no further training.

| Event | Task | Cases | Familiar | Partner, 95% interval | Partner, direct policy | Partner, scores only |
|---|---|---:|---:|---:|---:|---:|
| Answer | Majority | 28,219 | 68.62% | 35.17% [33.46, 36.89] | 36.02% | 57.74% |
| Answer | Parity | 33,269 | 66.83% | 38.51% [37.32, 39.70] | 39.55% | 56.65% |
| Check | Majority | 56,770 | 63.11% | 45.22% [43.82, 46.63] | 46.48% | 50.56% |
| Check | Parity | 55,966 | 63.68% | 45.58% [44.16, 47.01] | 46.15% | 50.61% |

The analysis used 12 independent pairs of archived networks. It averaged monitor directions and channel orders before computing nominal paired Student intervals across pairs. The counts do not double-count the mirrored directions. Each pair had at least 1,872 cases in each task and event category. The smallest actual-switch subset contained 466 cases.

For the answer test, the familiar minus partner gap was 33.45 percentage points on majority and 28.32 points on parity. The corresponding checking gaps were 17.89 and 18.10 points. Since opposite choices were correct on the two routes, relying on the familiar body even when it was idle could drive partner accuracy below 50%. Neither a score near zero nor a large familiarity gap alone establishes self-awareness. The score-only control actually transferred better. Across the two actual-switch subsets for each event, the delayed model's accuracy with current feedback was 52.1–54.6%. The familiar and partner columns above instead evaluate both possible routes on every eligible case.

## Causal and methodological limits

The preselected direction for checking moved its intended readout by only .006 and .004 normalized units above a random edit. The answer directions moved their intended readout by .031 and .044, below .30. Answer edits also shifted the check readout by .224 and .230, above the .15 limit. All detailed metrics are in the summary. Ineffective linear edits do not rule out nonlinear representations.

The trained bodies have different neural coordinate systems. Feeding an unfamiliar body's raw units into a frozen monitor can produce misleading activity even if the bodies solve the same task. The partner also differs in its history. Calibration directly signals the current routing, so this cannot establish spontaneous discovery of agency. The findings apply to this transfer design and leave Level 9 unresolved.

## Reproduction

From the parent experiment directory, with the parent requirements installed, run the following.

```bash
python unpack.py
bash study316/run.sh
(cd study316 && sha256sum -c outputs.sha256)
```

Both runs used the published code. The second run used a separate working directory and reproduced all three CSVs byte for byte. An initial checksum command looked for the CSVs from the parent directory. Running the check inside this directory resolved the path error without modifying or rerunning the experiment. There are no new trained weights. The three CSVs contain all saved outcomes. Task 1 is majority and task 2 is parity. The event-specific and switch counts repeat for both members of each pair in the individual-monitor file.
