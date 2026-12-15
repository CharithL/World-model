# HCWM 2.3 | A good signal ranking did not establish longer survival

[Fixed plan](PLAN.md) · [All selections](results/pairs.csv) · [Summary](results/summary.csv) · [Paired differences](results/contrasts.csv) · [Weights](results/weights.zip)

The earlier [shuffled test](../fresh/README.md) exposed a frequency bias. The adjusted count rule stopped selecting the shuffled signal (0 of 32 versus 31 of 32 for the original). With real histories it still selected a redundant summary in all 32 sets. Past errors help predict future errors. This makes them attractive to a count rule even when the recurrent network can already use them.

## Fresh data with a weaker signal

All five rules saw the same noisy X, clipped previous error tally and six noise channels. Each had one refit opportunity and an identical validation rule. The learner could revert to its saved core. Mean survival uses 1,024 common lives for each of 32 sets. The unexpanded core averaged 51.252 steps.

| Screening rule | X ranked first | X retained | Deployed steps | Gain over core |
|---|---:|---:|---:|---:|
| Original counts | 0/32 | 0/32 | 51.252 | 0 |
| Frequency-adjusted counts | 0/32 | 0/32 | 51.252 | 0 |
| Original prediction residual | 32/32 | 29/32 | 51.369 | +0.117 |
| Frequency-adjusted residual | 32/32 | 29/32 | 51.369 | +0.117 |
| Counts after subtracting risk by tally | 32/32 | 29/32 | 51.369 | +0.117 |

**The primary survival criterion failed.** The paired difference for adjusted residuals against adjusted counts was +0.117 steps (95% interval −0.189 to +0.422). Fifteen of 32 checkpoint means improved. In the three rejected X cases deployment kept the core. Every rule rejected all 32 null proposals. The adjusted residual and tally-aware rules picked the same candidate on the signal panel, so the paired survival difference between them was exactly zero. The latter rule was supplied the summary used to construct the distractor. Its success limits claims that this comparison requires a neural predictor.

The independent test loss improved by an average 0.00420 nats per step for X refits. A small error-prediction gain can leave action choices nearly unchanged or alter them unhelpfully. This experiment does not isolate why the gain failed to transfer. The earlier nine-step improvement involved a fully informative signal. Here half of X draws were replaced by uniform noise. Do not combine the two estimates.

## Reproduce and inspect

From experiments/HCWM_23 use a new output directory.

```bash
JOBS=4 bash adjusted/run.sh adjusted/replay
(cd adjusted/replay && sha256sum -c ../results/outputs.sha256)
```

The [code and plan](https://github.com/CharithL/World-model/commit/e98617f5e1b5c8296528d5ee3cbc25205a54b9d5) were published and verified first. Five workers completed the first run and three repeated it. All three CSV files and the model archive matched byte for byte. The first column identifies the 0–31 checkpoint number. Within each numbered NPZ in weights.zip, the model column gives the prefix. Suffixes _0 to _3 hold the recurrent weights, input embeddings, output weights and bias, and _4 holds the training trace. The 320 decisions used 96 distinct refits. Names are local to a checkpoint. Load the panel name with pandas keep_default_na=False to preserve the word null. Shuffled picks are defined for the signal panel only. Model test gains and refit lives include rejected refits. The life column includes the fallback.
