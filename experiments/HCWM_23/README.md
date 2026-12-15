# HCWM 2.3 | When should a recurrent predictor add a signal?

[Adjusted comparison](adjusted/README.md) · [Fresh simulation](fresh/README.md) · [Two-page report](HCWM_23_report.pdf) · [Protocol](PLAN.md) · [Decision counts](results/routing.csv) · [Paired effects](results/contrasts.csv) · [Checks](results/checks.csv) · [Data guide](DATA.md) · [Run log](RUN_LOG.md)

**The learner found a useful observation and relied on its history.** Adding the observation extended survival by about nine steps. Counting mistakes within the same contexts found the right observation just as often. That tie leaves the specific contribution of subtracting predicted risk unresolved.

## What changed

We kept the [HCWM 2.2](../HCWM_22/README.md) switching faults and [2.2A](../HCWM_22A/README.md) controls. We changed how the learner sees delay. The main network learns to predict mistakes from actions, observations and outcomes. It gets no fault labels. Separate references receive true delay, and one also gets fault labels during training.

1. **Explorer** motivates trying combinations of existing observations A and B first.
2. **C1/C2** motivates testing what remains unexplained. For each of eight candidate streams, the diagnostic asks whether observed mistakes minus predicted risk vary with its value within the same A,B context. It uses a held-out score, followed by a separate prediction test before admitting a candidate. This adapts the structured-error idea without using Kruskal or CUSUM.
3. **DESCARTES** motivates intervening on memory and on units carrying fault information. Both tests include control interventions.

We supplied the candidate observations, the decision procedure and the payoff rule. A new 16-unit recurrent network was fitted by backpropagation for each distinct input and objective. This study tests a proposed learning mechanism. It leaves open whether evolution could discover it or an agent could invent an observation.

## Which changes helped?

The first 16 seeds and 16 new confirmation seeds used identical rules. Counts below cover all 32 seeds per condition. Scores and lifespans are confirmation means. A net score is the percentage of correct choices minus the percentage of opposite choices, balanced across the two faults. Chance is 0 and perfect is 100. Lifespan is capped at 96 steps.

| Available information | Added a stream | Switching net | Matched net | Mean lifespan |
|---|---:|---:|---:|---:|
| A and B together reveal delay | 0/32 | 44.64 | 1.76 | 61.15 |
| One candidate X reveals delay | 32/32 | 42.13 | 1.63 | 60.24 |
| Only A and X together reveal delay | 32/32 | 42.92 | 1.65 | 60.25 |
| No sensor reveals delay | 0/32 | 0.78 | 0.00 | 51.13 |

The selected stream was correct in every expansion. Both panels passed all 26 predeclared checks. Validation accepted every candidate that crossed the screening threshold, so these data cannot show how often validation prevents an error.

In the two expansion conditions, keeping A and B alone gave 51.13 steps. The paired survival gains were **9.11 steps** (95% interval 8.74–9.45) and **9.12** (8.68–9.55). The first panel gained 8.83 and 9.06 steps. A Bayesian policy with true delay achieved 61.98 in confirmation. Adding X reduced predictive log loss by about 0.037 nats per step against an equally large model given an irrelevant stream. With delay already available through A and B, recombination alone reduced loss by 0.033 relative to A alone.

## What did the network actually use?

| Confirmation intervention | X alone | A with X |
|---|---:|---:|
| Intact switching net | 42.13 | 42.92 |
| Replace X while writing history | −0.27 | 0.64 |
| Replace irrelevant B while writing history | 42.18 | 42.50 |
| Net points lost by replacing four fault-correlated units | 15.70 | 18.03 |
| Net points lost by replacing four random units | 5.13 | 5.95 |

The query stayed intact. Replacing X in memory alone brought performance near chance. The four units ranked on separate examples caused 10.56 (8.35–12.92) and 12.07 (9.91–14.34) points more damage than random units. This supports reliance on the selected history. Mixed activations may be unusual for the network, and the experiment cannot identify a unique internal concept or establish a self-model.

## What still needs explaining?

- **Simple selection tied.** Conditional raw mistake counts ranked X first in 32/32 seeds in each expansion condition. Ignoring context gave 32/32 with X alone and 6/32 with A and X. The count rule was evaluated for ranking only. The two encodings differ by relabeling X within A, so their conditional rankings represent paired evidence.
- **Matched discrimination remained weak.** On pairs holding error positions, short-delay events, the last event and delay counts fixed, the learned networks scored 1.63 and 1.65. A specialized high-delay count rule with true delay scored 26.45. Even the supervised network scored only 5.22 there, despite reaching 50.85 on switching histories. Passing the positive-effect threshold permits a small effect.
- **Next decisive test.** Put a distracting observation correlated with an already predictable part of the history alongside a weaker signal that explains genuinely new errors. Give conditional counts and residuals identical selection budgets, validation and deployment rules. Compare survival and false additions on fresh seeds.

Intervals are nominal paired bootstrap intervals over seeds, with 20,000 resamples. All tables and model archives matched byte for byte in a second run with a different worker count. See [reproduction instructions](PLAN.md#reproduction) and [output hashes](results/outputs.sha256).
