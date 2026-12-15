# HCWM 3.31 | One learner adapts to a hidden change in feedback

[Plan](PLAN.md) · [Paired recovery](results/paired.csv) · [Event curves](results/recovery.csv) · [Identification](results/channels.csv) · [Choices](results/choices.csv) · [Intervals](results/summary.csv) · [All criteria](results/criteria.csv) · [Run and replay](RUN_LOG.md)

**The learned state adapted in both directions.** On 63,495 matched lifetimes with at least six informative responses after the change, identification rose from **66.27%** at the change to **90.03%** just after the sixth such response. The gap to a matched stable environment shrank from **19.28 to 0.86 percentage points**. At the separate final query the learner identified the active controller in **85.38%** of cases, 4.97 points above a simple adaptive mixture. The primary decision test showed no clear advantage over that mixture.

## What changed during a lifetime?

A change in reported movement could reflect a switch of the active controller or a reversal of the sensor. The simulator exchanged which event happened more often, without warning the learner. A paired copy kept the same commands, movements, score streams and candidate interventions. For each switched history, its stable comparison also had exactly the same realized responses from the observation just before the switch onward. The comparison isolates the influence of earlier experience.

The learner predicted ordinary answers and requests for checks before seeing the realized outputs. At evaluation its weights stayed fixed. It could adapt only by changing its internal state. Neither the active identity nor the change schedule was an input. An observation counts as informative when the two bodies would have produced different responses. Only the evaluator uses that definition.

![Controller identification by number of informative responses in both directions](recovery.svg)

The curves show all histories reaching each event count. The primary comparison below holds eligibility fixed across time. Of 65,536 evaluation lifetimes, 2,041 lacked six informative observations. They still contribute to final identification. Both directions and their stable versions reuse each lifetime.

| Earlier environment → later environment | At the change | After six informative responses | Stable control at change | Stable control after six |
| --- | ---: | ---: | ---: | ---: |
| More body switches → more sensor reversals | 66.13% | 89.96% | 85.50% | 90.86% |
| More sensor reversals → more body switches | 66.41% | 90.09% | 85.60% | 90.92% |
| Equal-weight mean | 66.27% | 90.03% | 85.55% | 90.89% |

The raw gain was 23.76 points. Some improvement also occurred without a change, since the later measurement immediately follows informative evidence. Subtracting the matched stable improvement gives **18.41 points of gap closure** (nominal 95% interval 17.66–19.17). The remaining 0.86-point gap (0.75–0.97) indicates incomplete recovery. The sixth-event prediction and the scheduled final query have different timing and eligibility. The difference between their accuracies cannot establish subsequent forgetting.

With the same four most recent observations, changing the earlier history changed the predicted channel on 18.68% of eligible trials. Earlier experience consistent with the current regime improved accuracy by 11.62 points (11.23–12.02). A scalar adaptive rule also showed history dependence. This test alone cannot distinguish a self-model from contextual strategy selection.

## What the state contributed

The test used new pairings of previously evaluated controllers and held-out fast and slow probabilities of .32 and .025. Training used .25 and .04. The table averages the two directions at the scheduled final query.

| Method | Identification | Opposite-order decisions |
| --- | ---: | ---: |
| Recurrent selector with soft weights | 85.38% | 59.03% |
| Same selector choosing one channel outright | 85.38% | 61.38% |
| Follow movement changes after the last match | 71.37% | 57.34% |
| Keep the last matching controller | 71.50% | 57.51% |
| Adaptive mixture of these two rules | 80.40% | 59.37% |
| Adaptive mixture choosing one channel outright | 80.40% | 59.77% |
| Frozen 3.29 selector | 73.39% | 57.13% |
| Retain only the last four observations | 77.50% | 57.98% |
| Transplant an opposite state at the query | 14.44% | 43.74% |
| Transplant four observations earlier | 66.35% | 56.27% |
| Transplant a random state | 50.11% | 51.77% |
| Analyst filter with known laws and exact decoder | 93.87% | 62.98% |

The opposite-state intervention held the query and recipient's value forecasts fixed. Identification fell by 70.94 points (68.63–73.24). Random replacement scored 35.67 points above opposite replacement. This supports a causal role for the content of memory. The known-law filter had privileged information. The new architecture and training distribution also differ from 3.29, so the frozen comparison cannot isolate one cause.

The two fixed rules have complementary strengths. Keeping the last matching channel scored 84.64% when the sensor became less reliable. Following movement changes scored 84.56% when control began changing more often. The learned selector achieved 85.37% and 85.39% respectively. Its large average gains over fixed rules reflect consistency across environments.

## Where the result stops

Identification exceeded the adaptive mixture by 4.97 points (4.06–5.89). The difference on the equally weighted mean of opposite-order choices was **−0.34 points** (−0.96 to +0.28). A correct channel estimate can still produce the wrong ranking when the value estimator is inaccurate or the channels receive similar weights. Choosing one channel outright improved the descriptive mean to 61.38%. This comparison was secondary and cannot replace the primary soft-weight test.

| Opposing rankings | Primary selector | Nominal 95% interval | Last four only | Adaptive mixture | Hard selector |
| --- | ---: | ---: | ---: | ---: | ---: |
| Majority answer | 65.35% | 62.84–67.85% | 63.58% | 65.85% | 69.37% |
| Parity answer | 62.31% | 61.23–63.39% | 60.85% | 63.09% | 65.52% |
| Majority check | 54.93% | 52.95–56.91% | 54.33% | 54.57% | 56.06% |
| Parity check | 53.55% | 51.58–55.53% | 53.17% | 53.97% | 54.58% |

Of 20 prespecified bounds, 16 passed. Adaptation passed 4/4 and tracking passed 6/6. The comparison against the adaptive mixture passed 1/2 and transfer passed 5/8. The mean decision advantage over the mixture missed its threshold. Both checking lower bounds fell short of 55%, and the parity-check advantage over a four-observation reset had a lower bound of −0.07 points. All intervals use eight disjoint controller-pair means after averaging four fits and, where relevant, both switch directions. Intervals are nominal and unadjusted.

**Independent Level 9 remains unresolved.** Two streams of action scores, a learned response decoder from 3.29, the agreement feature and the 3.26 value estimator were supplied. Commands were externally randomized. The experiment shows adaptation to which source explains a change in feedback. Whether an organism can discover its own action channel, intervene to identify it and use that discovery to improve decisions remains open.
