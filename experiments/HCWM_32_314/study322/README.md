# HCWM 3.22 | The network could largely ignore movement

[Protocol](PLAN.md) · [Decisions](criteria.csv) · [Pairs](pairs.csv) · [Intervals](summary.csv) · [Weights and individual runs](checkpoint.zip) · [Execution](RUN_LOG.md)

The model scored **60.60%** on matched normal and reversed movement (95% interval 60.14–61.05%). Training an otherwise identical model with movement hidden yielded **60.54%**. The paired advantage of 0.057 percentage points had an interval of −0.002 to +0.116 points. This fails the planned five-point margin. A simple count of recent matches achieved **94.99%**. The observations contained much more information than the learned selector used.

| Sensor condition | Learned channel | No movement | Frozen 3.21 | Match count |
|---|---:|---:|---:|---:|
| Normal | 60.62% | 60.55% | 99.20% | 95.01% |
| Inverted throughout, matched movements | 60.58% | 60.53% | 1.13% | 94.97% |
| Polarity changes with probability .04 | 60.59% | 60.55% | 49.69% | 81.66% |
| Inverted for one observation and query | 60.51% | 60.54% | 0.18% | 10.04% |
| Inverted for eight observations and query | 60.56% | 60.55% | 0.50% | 94.94% |

The pairs use the same commands and reported movements. The controlling route is reversed at every step, which changes past realized answers and checks. When those outcomes were also hidden, paired accuracy was exactly 50%. A real final switch and a false report with identical inputs also averaged exactly 50%. On the latter pair, viewed separately, performance was 28.72% on real switches and 71.28% on false reports. The agent favored staying with the previous controller.

Four of six reliability bounds and one of two stronger comparisons passed. The selector beat a direct payoff policy on conflict decisions (58.64% versus 53.17%) but fell 34.40 points behind the simple count on controller identification. This is insufficient for a claim of learned sensor reliability or reflective self-modelling. The eight-step counter assumes constant polarity within its window. Its weakness immediately after real reversals shows where this assumption hurts.

## Reproduce

From experiments/HCWM_32_314 run the following. Use an isolated copy to leave the saved results intact.

```bash
JOBS=4 bash study322/run.sh
(cd study322 && sha256sum -c outputs.sha256)
```

The model sees two supplied maps and four candidate combinations. Twelve fitted models comprise four initializations each of the selector, movement-free control and direct policy. Each evaluation pair contributes one mean. The eight pairs share 65,536 distinct evaluation episodes across conditions. Intervals are nominal and conditional on these previously studied bodies. The 3.21 comparison uses fresh histories here.
