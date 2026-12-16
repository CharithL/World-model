# HCWM 3.45A | What a single reliability factor misses

**Both mathematical feasibility tests passed.** In the partial change (C★), an online Bayesian observer earned **0.14086 more net points** than the best regime-informed global direction with selective abstention. The comparator knew when the change occurred. It could choose one direction for the whole diagnostic and ignore any subset of readings. The observer had to infer the current rule from the same counts and randomized repair outcomes available to the online comparisons.

[Approved design](PLAN.md) · [Frozen protocol](PROTOCOL.md) · [Decision table](results/gates.csv) · [Output guide](DATA.md) · [Execution and replay](RUN_LOG.md)

## What the experiment measures

The 3.44 diagnostic counted disagreements in eight repeated computations. In this study a new fault is drawn at each decision. The relationship between the count and the useful repair can persist or change. In C the whole preference reverses. In C★ only counts 0 and 4 reverse. Equal probability mass moves in each direction, leaving the observed count distribution unchanged. No count history alone identifies the active regime. The information comes from how repair success depends on the count and which operation was repaired.

A quarter of trials in expectation had randomized repairs with outcome feedback. The observer chose freely on the remainder without seeing those outcomes. Rewards are conditional expectations on the actual regime and reading, including the randomized trials and packet fee. Units are 100 times mean net tokens. The primary sure payment was 0.875. The samples for inference were 2,048 independent paired lifetimes per condition. The 13,488,881,664 individual decisions are dependent within lifetimes.

## Prespecified results

| Cell | Regime-informed comparator | Online | Comparator | Paired gain | 97.5% interval | Ceiling U | Fraction of U | Future half-gain target |
|---|---|---:|---:|---:|---|---:|---:|---:|
| C | Keep original direction or abstain | 88.43888 | 87.82968 | +0.60921 | 0.59820–0.62021 | 0.65873 | 92.48% | 0.30460 |
| C★ | Best global direction or abstain selectively | 88.37900 | 88.23814 | +0.14086 | 0.13767–0.14405 | 0.18559 | 75.90% | 0.07043 |

Both lower limits exceed zero. The half-widths were 0.01100 and 0.00319 points, respectively 1.81% and 2.27% of the measured gains, below the 25% limit. The family of two intervals uses Bonferroni protection. The future targets are half the **observed** gains above the same privileged comparisons. The exact ceilings average perfectly balanced regimes, while the observed time fractions fluctuate. The full opportunity is small in absolute reward units. C★ gained about 0.001409 token per decision.

In C, a global reversal informed of the regime exactly ties full rule knowledge. The signed scalar using the common online information scored 88.43903 against the full online observer's 88.43888. This is the intended sign control. In C★, the same-information global comparator scored 88.21603 and the projected signed scalar scored 87.87155. The primary comparison uses the more demanding 88.23814 reference. Separate scores within a particular cell may favor a restricted online rule because the full observer optimizes over the six-cell prior.

## Detecting a change

Information from the review agrees with the recalculated rates in all six directions. The evidence scale divides log(20) by the per-decision relative entropy for a fixed alternative, starting from even odds. The empirical observer usually had prior evidence for the old regime at the switch. These measures answer different questions.

| Change | Evidence scale in decisions | Median to 20:1 with cell known | Median with cell hidden | Hidden observer censored / switches |
|---|---:|---:|---:|---:|
| C enters | 1,065 | 2,262 | 2,397 | 92 / 8,233 |
| C returns | 1,065 | 2,257 | 2,274 | 152 / 8,228 |
| C★ enters | 3,182 | 5,938 | 6,356 | 395 / 8,238 |
| C★ returns | 3,204 | 6,055 | 6,219 | 558 / 8,185 |
| D weakens | 16,713 | 23,429 | 25,579 | 1,668 / 8,204 |
| D returns | 16,939 | 23,498 | 26,098 | 2,211 / 8,231 |

Medians use Kaplan–Meier estimates with right censoring at the next switch or end. The blind version requires 20:1 for the correct joint cell and active regime. On C★ entry the informed observer's median starting log odds were −3.94, about 51:1 against the new regime. The blind median consumed about 4.6% of a mean 137,216-decision period. The [transition results](results/detection.csv) include wrong high-confidence entries and switches that ended too soon. A first threshold crossing does not imply permanent correct identification. D supports retaining the longer common schedule. During D returns, 26.9% of switches were censored for the blind observer.

## Ambiguity and controls

At a sure payment of 0.875 the blind observer chose a repair on 99.919% of free trials in stable A, 0.00060% in B, 89.71% in weakened or normal D, and 0.711% in E. B and E had exactly 50% expected forced localization. At 0.865 both favored attempting repair even with no location information. This sensitivity to price is why abstention alone is weak evidence for metacognitive ability. The 0.885 payment influenced the choice of 0 ↔ 4 and is a design check.

[All policies](results/scores.csv) · [Decisions by price](results/choices.csv) · [Calibration](results/calibration.csv) · [Exact checks](results/checks.csv) · [All swaps](results/pairs.csv) · [Rates](results/rates.csv)

## Limits and next decision

This experiment supplies the possible rules, transition hazard, fault prior and feedback design to an ideal observer. The scores establish a measurable incentive to recover the changed readings. Only C★ lies outside the family of a single signed reliability factor for repair forecasts. A small count-specific lookup table may suffice. No agent learned the mapping here. There was no C2 implementation, memory intervention or neural training.

For a later specificity test, compare a learner that can retain alternative tables with a signed reliability update, a flexible table updated in place, and a count-specific decision rule. Ask whether a durable alternative helps selectively in C★ and whether preventing retrieval removes that benefit when the original mapping returns. An identical external service remains observationally equivalent at this interface. Independent Level 9 is unresolved. Stop here for review.
