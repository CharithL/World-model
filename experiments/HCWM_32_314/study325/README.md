# HCWM 3.25 | The identity of the active controller changes the result

[Plan](PLAN.md) · [All pair means](results/pairs.csv) · [Intervals](results/summary.csv) · [Criteria](results/criteria.csv) · [Four fitted policies](results/models.npz) · [Run record](RUN_LOG.md)

When two controllers would react in opposite directions, the same regression anticipated the response substantially better once the evaluator identified which controller mattered. Keeping sixteen separate time positions in a new linear model produced little benefit. **All eight tests of the value of known identity passed. None of the twenty tests of autonomous use of temporal order passed.**

## Same episodes, different access to identity

Each row uses interventions for which the two controllers would rank the options in opposite directions. A check means requesting more information. Percentages average the eight evaluation pairs equally and give each direction of the incentive equal weight.

| Task and event | Cases | Original compression | Pooled | Ordered | Identity shuffled | Identity supplied | Wrong identity |
|---|---:|---:|---:|---:|---:|---:|---:|
| Majority answer | 1,623 | 53.36% | 53.11% | 52.24% | 50.87% | 76.94% | 25.59% |
| Parity answer | 2,162 | 50.63% | 51.23% | 50.66% | 49.61% | 72.31% | 28.85% |
| Majority check | 2,684 | 50.12% | 49.93% | 50.18% | 49.55% | 60.78% | 38.26% |
| Parity check | 2,911 | 49.12% | 49.45% | 50.01% | 49.64% | 59.37% | 40.02% |

The evaluator duplicated both similarity columns of the selected stream across the two slots of the original regression after fitting. The improvement over shuffled identity was 26.07 points [23.29, 28.86] and 22.69 [19.42, 25.97] on answers, 11.23 [7.82, 14.64] and 9.74 [6.02, 13.45] on checks. These are nominal paired 95% intervals. A simple similarity calculation with the same extra identity information also ordered answers well (77.44% and 71.76%). It achieved 50.81% and 49.84% on checks. The original compressed model and new time models have different bases. Pooled versus ordered is the matched comparison within the new basis.

## What remains open

The sensory evidence contains response information conditional on which stream one reads. This does not establish that the learner can infer the active stream from its available evidence. The privileged manipulation can create unusual duplicated inputs. The artificial twins with identical observations and opposite scoring labels gave exactly half credit in aggregate, as required. Ordinary simulated episodes need not share that ambiguity. A failure of a linear model with separate lag coefficients leaves interactions between historical evidence and the expected consequence of an intervention untested.

The next test should keep the inputs fixed while allowing such interactions. A separate condition could retain the history of each controller's unmodified action strengths and measure the benefit of that additional information. Independent Level 9 remains unresolved.

## Files

Results include both the primary opposite subset and all discordant cases. In models.npz the prefixes full, preferences, pooled and ordered denote the fitted regressions. Suffixes 0, 1 and 2 give means, scales and regression coefficients. The plan contains commands for a clean replay.
