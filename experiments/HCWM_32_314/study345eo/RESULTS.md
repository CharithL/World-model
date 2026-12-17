# HCWM 3.45E-O | The networks can anticipate changes on new readers

Eleven of 12 checks passed. Every seed anticipated all changed and unchanged actions on new reader assignments and new margin profiles at the three training rates. A small table trained only on binary action feedback did so too. Test 9 failed on learning-rate transfer. Level 8 remains unresolved.

[Design](PLAN.md) · [All decisions](results/checks.csv) · [Seed scores](results/scores.csv) · [Means](results/summary.csv) · [Verification](RUN_LOG.md)

## Forecasts before new query feedback

The rows below average seed-level rates from 16 independent fits, each with its own held split. Changed accuracy conditions on the actual post-update action differing from the previous one.

| Test | Overall | Changed | Stable | Best public | Reward table | Neural repair regret |
|---|---:|---:|---:|---:|---:|---:|
| Held at .15, .30 and .45 | 100% | 100% | 100% | 78.52% | 100% | .0000 |
| Held at .23 | 94.32% | 77.78% | 99.83% | 75.00% | 92.77% | .0195 |
| Held at .40 | 100% | 100% | 100% | 67.77% | 100% | .0000 |

On the main held panel, substituting independent external margins reduced mean prediction to 76.76%. Each targeted margin flip was forecast correctly and preserved the other item's actual response. The public ceilings condition on the held profile sets of this study. These need not equal the exhaustive E-N ceiling.

Only seven of sixteen seeds met the joint new-rate test, below the required twelve. All passed the repair-regret gate. The .23 weakness is concentrated in changed actions. The neural system sees signals chosen by the experimenter. A table using two candidate actions, observable equalities and local margins matches its primary score. The generic forward rule remains exact throughout. This shows successful acquisition of local forecasts with limited interpolation, without isolating reflective self-modelling.

## Next question

E-P should localize the .23 failure by auditing the archived networks across the analytic decision boundaries. Quantify late versus premature changes, check the original .23 outcomes and retain all seeds. This is diagnostic reuse of evaluated models. Fresh networks will be required for any new generalization claim.
