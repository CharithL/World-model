# HCWM 3.35 | Learned expectations help catch surprising errors and conceal familiar ones

[Plan](PLAN.md) · [Exact audit](results/audit.csv) · [All ten criteria](results/criteria.csv) · [Methods](results/panels.csv) · [Memory errors](results/errors.csv) · [Reproduction](RUN_LOG.md)

**All 40 seed sets earned more from genuine context than from shuffled context.** The gain was 3.60 net reward points (paired 95% interval 3.54 to 3.66), exceeding the 1.82-point threshold. In the separate condition with no context labels, recent experience improved net reward by 0.98 points (0.95 to 1.01). Neither condition showed superiority over direct payoff learning. Independent Level 9 remains unresolved.

## What was learned?

The rate of memory failure was independent of context. Agents received no reliability warning. In one experiment a meaningless label indicated which of two sensor orientations was more common. The label's mapping was reversed for half the agents. In a second experiment the prevailing orientation changed slowly. The agent could use a count of ones among the first memory copies from the last seven trials. We supplied the window and counting operation. No orientation label was visible in this second experiment.

After training, the label learner's mean prediction for a fresh rest reading of one was **23.61%** in the context favoring zero and **76.38%** in the context favoring one. The exact frequencies including sensor noise were 23.60% and 76.40%. With history alone, estimated probabilities rose from 26.99% after seven zeros to 73.01% after seven ones. These are [learned response statistics](results/priors.csv). A table of conditional forecasts can produce them without an explicit representation of a prior.

## Controls and decision value

One net point equals .01 of maximum gross reward. Scores include check costs. Each column uses independent evaluation draws and a different information source. The paired comparisons are within each column.

| Method at cost .12 | Label | Recent experience |
| --- | ---: | ---: |
| Ideal observer with the same information | 80.125 | 77.428 |
| Predictive planner | 80.091 | 77.245 |
| Direct payoff rule | 80.089 | 77.240 |
| Shuffled during training and testing | 76.492 | 76.265 |
| Feature omitted | 76.501 | 76.449 |
| Feature only for choosing a check | 77.240 | 76.668 |
| Feature only for terminal steering | 76.612 | 76.435 |
| No checks, with feature | 77.190 | 74.996 |
| No checks, without feature | 72.806 | 72.813 |

Unlike the fault warning in [3.34](../study334/README.md), a contextual prior helped even when checking was prohibited. The label added 4.38 points and recent experience added 2.18 points without any optional measurement. The total gain cannot be attributed to checking alone. The learned history advantage slightly exceeded the difference between the two ideal policies because the shuffled learner fell further below its own optimum.

## Causal test of rechecking

Hold the target, the four current readings and the evidence on the other axis fixed. Contrast the two labels, or set the preceding count to its two extreme values. On agreeing axes with the same provisional command under both alternatives, the probability of paying to remeasure the reference changed as follows.

| Feature changed | Memory typical | Memory unexpected | Difference | Retained |
| --- | ---: | ---: | ---: | ---: |
| Context label | 6.23% | 91.50% | +85.26 pp | 99.84% |
| Extreme history count | 7.79% | 82.86% | +75.07 pp | 95.89% |

The history intervention compares seven zeros with seven ones, not an average change in a naturally sampled history. The [unfiltered and matched results](results/interventions.csv) agree in direction. In separate symmetric fits with no useful pattern, both real and shuffled features produced equivalent net rewards within ±0.5 points.

## The cost of expecting familiar outcomes

Focus on agreeing memories that actually report the wrong sensor sign. These are evaluator-only subsets. Error is the final missed-token rate after any chosen check, including cases where no check was ordered.

| Error type | Blind learner | Informed learner | Consequence |
| --- | ---: | ---: | --- |
| Wrong and unexpected given the label | 79.57% | 19.14% | 60.43 pp fewer errors |
| Wrong but typical given the label | 79.30% | 90.80% | 11.49 pp more errors |
| Wrong and contrary to recent majority | 79.75% | 41.93% | 37.82 pp fewer errors |
| Wrong and consistent with recent majority | 79.61% | 80.54% | 0.93 pp more errors |

The two label effects were prespecified and passed correction. The two history splits are descriptive. Among all agreeing cases in the label panel, only 4.44% of typical readings were wrong versus 42.66% of atypical readings. Relying on typical readings usually paid off, but it made the rare exceptions particularly difficult to correct.

**Transfer limitation.** When the label association reversed at test without retraining, the label learner fell to 65.02 net points versus 76.49 for the shuffled control. A frozen learner trained to use a pattern also lost reward when that pattern disappeared. This differs from the symmetric control, which was trained from the beginning without an informative pattern.

## Interpretation and next question

Seven of nine secondary tests passed after Holm correction. The two misses were the comparisons against direct payoff learning, with differences of +0.0022 and +0.0046 net points. Neither was an equivalence test. The study met its operational criteria for useful experience-based checking. The simple direct alternative remains viable. [Seed contrasts](results/paired.csv) and [intervals](results/intervals.csv) include unsuccessful and diagnostic results.

The next unresolved question is whether an agent can learn to predict changes in its own memory reliability from past consequences when external sign frequencies remain symmetric. Remove the context label, the reliability cue and the supplied seven-trial count. Match the current observations, vary internal and external causes independently and compare against a direct rule with the same observations.
