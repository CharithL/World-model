# HCWM 3.27 | Does stronger survival pressure help?

[Protocol](PLAN.md) · [Means](results/summary.csv) · [Every seed and pair](results/scores.csv) · [Intervals](results/contrasts.csv) · [Criteria](results/criteria.csv) · [Generation trace](results/generations.csv) · [Populations](results/populations.zip) · [Execution](RUN_LOG.md)

**Extra penalties for errors during disagreement produced a small improvement with stored action scores. With the original information the controller stayed near chance. Neither condition met the full selection criterion.** Only the coefficients selecting which channel's prediction to follow evolved. Each of the 48 populations used 32 genomes over 48 generations and 64 lives per generation. This amounts to 4,718,592 genome–lifetime evaluations with shared draws. The underlying episodes are reused. These evaluations are not independent statistical units.

| Evidence | Training condition | Identify controller | Rank opposing options | Lifespan under targeted costs |
|---|---|---:|---:|---:|
| Original | Initial genome | 50.26% | 50.90% | 20.92 |
| Original | Ordinary | 50.70% | 50.95% | 20.94 |
| Original | Placebo | 49.99% | 50.64% | 20.88 |
| Original | Targeted | 50.31% | 50.71% | 20.89 |
| Stored scores | Initial genome | 49.63% | 50.61% | 20.90 |
| Stored scores | Ordinary | 60.00% | 53.76% | 21.27 |
| Stored scores | Placebo | 58.89% | 53.58% | 21.31 |
| Stored scores | Targeted | 62.34% | 54.50% | 21.43 |
| Stored scores | Fixed eight-step counter | 84.61% | 61.84% | 22.37 |
| Privileged identity | Known controller | 100% | 66.31% | 23.02 |

Controller identification uses all cases. The ranking column weights the four task and output combinations equally on cases where the two controllers prefer opposite interventions. Lifetime is the mean number of energy-limited decisions out of 32. All evolved policies faced the same fresh evaluation scenarios. The counter uses recorded scores even where shown as a common reference in the raw table.

## What changed under pressure

With records the targeted policy gained 0.74 percentage points over ordinary selection and 0.92 points over placebo on opposing options. Against placebo the 95% interval was 0.53–1.32 points across body pairs and 0.05–1.80 points across seeds. Both missed the required two-point advantage. All four mean endpoint differences were positive. Survival improved by 0.12 decisions relative to placebo, with a paired interval of 0.03–0.21 across bodies and −0.03 to +0.27 across seeds. The two interval calculations describe different sources of variation in the same experiment.

Three of fourteen bounds or direction checks passed with the original inputs, nine of fourteen with stored scores. The matched comparison supports a modest benefit of targeted pressure given extra information. Fitness only measures energy-limited survival under imposed costs. No physical state other than energy links successive episodes. The results leave open whether an agent would independently learn to keep a useful history or model itself.
