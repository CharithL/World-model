# HCWM 3.32 | Better tracking only slightly improved choices

[Plan](PLAN.md) · [All five tests](results/criteria.csv) · [Method means](results/means.csv) · [Differences and intervals](results/contrasts.csv) · [Pair-level results](results/paired.csv) · [Cell breakdown](results/cells.csv) · [Run and replay](RUN_LOG.md)

**Stop the frozen selector series.** The trained selector identified the active controller 85.76% of the time, versus 80.67% for a simple adaptive rule. Under the original hard-selection comparison, the learner made better decisions on fresh trials. Under the primary test, mixing its forecasts reduced regret by just 0.117% of the available reward range. The threshold was 3%. Both the size of the effect and its uncertainty matter here.

## Which comparisons held up?

The scheduled comparison used 65,536 fresh lifetimes across the same eight evaluation pairs as 3.31. Each lifetime occurred in both directions of the regime change. Each of four frozen selectors saw the same cases. The analyses average within a pairing before comparing eight paired observations. Nominal 95% t intervals below describe variation across those pairs. The [full table](results/criteria.csv) also gives the cluster bootstrap and the tests against the declared effect thresholds.

| Prespecified comparison | Estimate | Nominal 95% interval | Decision |
| --- | ---: | ---: | --- |
| Soft regret reduction, percentage of reward range | +0.117% | +0.043 to +0.190% | Below 3% |
| High-gap choice accuracy gain | +0.33 pp | +0.10 to +0.57 pp | Below 2 pp |
| Identification gain averaged across channel orders | +5.08 pp | +4.48 to +5.69 pp | Passed |
| Decrease in absolute calibration slope error | 0.309 | 0.303 to 0.314 | Passed |
| Hard versus hard, opposing preferences | +1.32 pp | +0.89 to +1.76 pp | Passed separate test |

The first four tests used Holm correction with a .04 budget. The last used a one-sided .01 threshold (p = .000095). The gain in the primary test was small and positive. Its nominal 90% interval lay inside the exploratory equivalence margin of ±1.5% of the range. The prespecified superiority criterion failed. These statements are compatible.

The [saved 3.31 comparison](results/retrospective331.csv) was +1.62 points for hard selection and −0.34 for soft selection. In 3.32, choosing the more likely controller scored **61.38% versus 60.06%** for the hard adaptive rule. The descriptive gains were +2.16 points for answer preferences and +0.49 for check preferences, with the latter interval spanning zero. Soft selection scored **59.16% versus 59.72%**. These scores average the two tasks and two incentive types equally. They do not measure the size of the reward lost.

## What limits the decisions?

Regret is the payoff lost by choosing the worse of two interventions. The incentive is a random combination of the resulting answer and check signals. A high gap means that the active controller's two possible payoffs differ by at least 10% of the full range. There were 30,957 and 30,889 qualifying cases in the two directions. For 7,917 matched cases both controllers had a high gap and ranked the options in opposite orders. In this stricter subset the learner identified 86.24% correctly versus 81.54% for the mixture. Its soft regret reduction was −0.108% of the range (nominal interval −0.376 to +0.159%). The utility is synthetic and does not measure survival.

| Information available at the scheduled query | High-gap regret as % of full reward range | Correct intervention |
| --- | ---: | ---: |
| Adaptive mixture with frozen forecasts | 12.676% | 59.14% |
| Learned soft selector with frozen forecasts | 12.559% | 59.48% |
| Calibrated learner with frozen forecasts | 12.526% | 59.57% |
| True active controller with frozen forecasts | 12.000% | 60.99% |
| Learned soft selector with exact potential outcomes | 1.182% | 95.87% |
| True active controller with exact potential outcomes | 0% | 100% |

**Knowing what each intervention would do helped far more than knowing which controller was active.** Correcting the route alone saved 0.56% of the reward range. Supplying both controllers' exact outcomes saved 11.38%. The substitutions use simulator information. The second also resolves uncertainty that could be irreducible from the agent's observations. These results identify where information is lost in this pipeline. They do not show that a retrained value model could recover all of it. The two effects can interact.

Calibration moved the learner's average slope from 1.359 to 1.051 and reduced ten-bin expected calibration error from 0.062 to 0.036. Its regret gain was only 0.033% of the range. Masking only the current query scores in the value model also reduced regret descriptively to 12.286%. This leaves open the possibility that some supplied features transfer poorly.

## What did the controls rule out?

- Removing both streams of decoded action predictions reduced identification to **50.01%**. Removing command–movement agreement alone gave 73.64%. A four-response reset gave 77.80%, a random donor state 50.10% and an opposite-history donor 14.28%. These are dependence tests in a frozen system. A newly trained system with different observations could behave differently.
- Reversing forecasts at 20% of history steps changed 6.27% of the learner's intervention choices and 4.43% of the adaptive rule's. Both algorithms reacted. The learner's induced check rate changed by only +0.011 percentage points. The learner's induced check rate was 7.05 points higher on initially wrong answers after matching on task and filter certainty. The simple rule had a similar gap of 7.13 points. No agent chose its own test of decoder reliability.
- On four new controller pairs, the hard comparison was +1.31 points and the soft regret reduction was −0.028% of the range. On the early schedule with the original pairs, the corresponding figures were +1.09 points and +0.098%. These are separate descriptive panels. At the sixth informative event on the original schedule, identification was 89.92% on 63,454 eligible lifetimes, and the hard comparison was +1.51 points. See [eligibility](results/eligibility.csv) and the detailed denominators in the results archives.

## Decision for the next experiment

**Independent Level 9 remains unverified.** These results support adaptive tracking within a supplied pair of alternatives. A mechanism that infers context from recent evidence remains plausible. Permuting anonymous identifiers checks sensitivity to naming. It cannot establish that the learner monitors its own processing.

Design a new closed-loop study in which the agent chooses whether to spend a limited budget on a diagnostic action. Independently vary external dynamics, observation noise and faults in its own processing. Withhold inactive-controller forecasts, source labels and evaluator-selected hypotheses. Compare with an equally informed direct policy, an observer receiving the same action sequence and simple rules. Measure prediction of the agent's own errors before feedback, useful intervention choices and payoff after costs. Establish that these causes can be distinguished with the observations available to the agent before interpreting a failure. No such study was run here.
