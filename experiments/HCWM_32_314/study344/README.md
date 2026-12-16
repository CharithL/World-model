# HCWM 3.44 | Repeat computation located a fault relative to saved input

**The agent identified the faulty stage with 78.21% balanced accuracy when it could recompute an answer from the same saved input.** Accuracy fell to 50% when both stages received fresh noise and to 21.79% when the resampling order was reversed. Moving the faulty arithmetic to an external service with the same behavior left every result unchanged. The evidence identifies an operation relative to a cache. It cannot show that the agent recognizes the operation as its own. **Independent Level 9 remains unresolved.**

[Exact design](PLAN.md) · [Fit protocol](FIT.md) · [Nine tests](results/criteria.csv) · [Score table](results/summary.csv) · [Run record and restart](RUN_LOG.md)

## How identical first answers become distinguishable

The classifier learns to combine three signed cues. An upstream fault can reverse a cue before storage. A computational fault can subtract a learned contribution that should have been added. Either reversal produces the same decision score on a single pass. With 30% error at one stage and 10% at the other, the probability of corrupting the third vote is 34% in either case.

Each diagnostic challenge makes the other two votes cancel. The system computes an answer twice. If the received cue is saved, a source error persists across both answers. An arithmetic error can vary on each computation. The monitor sees only how many of eight pairs disagree. It learns from the success of its chosen repairs, without fault labels. All main competitors get the same observations and pay the same 0.2 points.

| Second computation | Pair disagreement if arithmetic is faulty | If source is faulty | Frozen policy accuracy |
|---|---:|---:|---:|
| Reuse input, recompute | 42% | 18% | 78.21% |
| Resample both stages | 44.88% | 44.88% | 50.00% |
| Hold arithmetic error fixed, resample source | 18% | 42% | 21.79% |
| Same computation performed by an external service | 42% | 18% | 78.21% |

The [ordered pair probabilities](bounds/pairs.csv) establish that the fresh condition is indistinguishable even with the two answers available individually. In the reversed condition, a policy informed of the reversal could recover 78.21%. The original policy kept its learned mapping. Its errors reveal which evidence it used.

The service is a computational control, implemented locally with an equivalent expression. Reassigning the operation to a provider after the cache changes no observable answer or payoff. The 78.21% score there measures downstream versus upstream identification. It does **not** measure an ability to tell local from remote execution. With equal prior odds those two implementations can be distinguished only at chance using this interface.

## Why four states mattered

After storing the diagnostic result, the agent learned which stage could be repaired and whether it cost 1.8, 4.0 or 6.2 points. It could accept or decline. In the ordinary goal, all three votes were independent and the last one mattered half the time. Repair of the faulty stage improved expected success by eight points before fees. A healthy-stage replacement gave no benefit.

| Disagreements | Probability of internal fault | Worth paying for arithmetic repair | Worth paying for source repair |
|---|---:|---|---|
| 0–1 | 5.90–17.13% | None | All three prices |
| 2 | 40.54% | 1.8 | 1.8 and 4.0 |
| 3 | 69.22% | 1.8 and 4.0 | 1.8 |
| 4–8 | 88.12–99.89% | All three prices | None |

The optimal binary diagnosis is simply to name the arithmetic stage after at least three disagreements. A single bit can carry that decision. The priced offers require four distinct response patterns. The exact search covered [all 3,281 partitions](bounds/partitions.csv) into at most three messages. The best grouping pools counts 3–8, losing a choice that matters at exactly three. All optimal choices are strict. Four messages suffice.

| Policy | Balanced diagnosis | Net points |
|---|---:|---:|
| True-law optimum | 78.21% | 84.08329 |
| Fixed four groups with fitted payoffs | 78.21% | 84.08329 |
| Learned scalar | 78.21% | 84.08287 |
| Uncompressed direct table | 78.21% | 84.08216 |
| Best possible three messages | 78.21% | 84.03987 |
| Substitute state for four disagreements at three | 78.21% | 84.03945 |
| Empirically fitted three messages | 77.99% | 84.03848 |
| Optimal without a test | 50.00% | 83.73333 |

The learned scalar exceeded the three-message ceiling by **0.04300 points** (nominal paired 95% interval 0.04222–0.04378). Substituting the state for four disagreements at three cost 0.04342 points while leaving diagnosis unchanged. The benefit of extra distinctions was small and confined to the later response. The fixed four groups used the exact solution as prior knowledge and attained optimal reward in every fit.

## Strength of the evidence

All nine registered tests passed across 40 fits and 41,943,040 calibration episodes. Test scores are exact expectations over the task distribution for each frozen fit. All 40 fits attained the same optimal diagnosis. Thirty-nine matched all 24 registered offer decisions at counts 1–4. Seed index 4 missed that criterion. Thirty-four reached optimal reward across every count within numerical precision.

The advantage over a direct table was only 0.000715 points. It passed the planned one-sided Holm test (adjusted p = 0.0367), while its nominal two-sided 95% interval included zero (−0.000071 to 0.001501 points). A count-based alternative remains credible. All seven exact and nine fitted output files replayed identically.

The system was given the probe design, what to repeat, the cache boundary, a disagreement count, a scalar architecture and repair actions. The result demonstrates a learned response to a provided diagnostic. It leaves open whether the agent can discover a diagnostic, identify a change in its meaning, or distinguish its own inference from an external service with identical consequences.

## Next test

A separate 3.45 could change which stage is held fixed without announcement. Give the agent a choice of tests and occasional feedback from chosen repairs. Before training, establish whether those consequences distinguish the two possible mappings under the same test budget. Preserve a control with indistinguishable histories and compare with a simple adaptive count rule. This would test discovery of what a diagnostic measures.
