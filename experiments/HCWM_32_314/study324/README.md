# HCWM 3.24 | Whose future response is being predicted?

**The learner anticipated some effects of interventions without supplied body maps. When the two controllers reacted in opposite directions, performance returned to chance.** Ten of twenty planned bounds passed. All four tests requiring the active controller to be distinguished from its partner failed.

[Plan](PLAN.md) · [All criteria](criteria.csv) · [Pair means](pairs.csv) · [Intervals](summary.csv) · [Weights](weights.npz) · [Run log](RUN_LOG.md)

## Why the opposite responses matter

Two controllers share the same external history. Offer the same two interventions to both. Suppose option A makes one controller answer 1 and option B makes it answer 0. The partner does the reverse. Both options can look equally attractive if the decision maker can predict a typical controller but has no way to identify which one is in control. These trials test whether the learner can favor the active controller's future response.

| Task and output | Different outcomes | Full learner | Current preferences | Shuffled history alignment | Simple similarity | Opposite order, full learner |
|---|---:|---:|---:|---:|---:|---:|
| Majority answer | 26.71% | 68.98% | 50.25% | 51.48% | 70.52% | 50.20% |
| Parity answer | 32.91% | 65.66% | 48.47% | 51.26% | 66.52% | 50.46% |
| Majority check | 41.90% | 56.58% | 49.29% | 56.28% | 50.73% | 50.22% |
| Parity check | 42.84% | 55.72% | 48.10% | 56.03% | 50.23% | 50.35% |

Different outcomes gives the fraction of histories where the interventions produced different responses in the active controller. Ordering scores use those histories. The last column further requires the partner to rank the options in reverse. Its nominal 95% intervals all include 50%. This subset contained 1,591 majority-answer, 2,177 parity-answer, 2,618 majority-check and 2,882 parity-check cases across eight evaluation pairs. Average percentages give equal weight to each pair.

## What survived removal of supplied maps

There was no per-controller fitting on the eight evaluation pairs. A generic ridge regression trained on 32,768 episodes from four other pairs. Each episode supplied the realized scalar payoff for one option only. Testing used 65,536 new episodes, unseen interventions and two transfer tasks. The original frozen controllers already knew the tasks. The new learner saw original action strengths, intervention masks, command and movement signals, prior responses and the similarity of two possible state snapshots to previous states. The simulator still provided those snapshots, separate channels and timing. No 3.19 prediction map was used.

The learned model beat the current-preference comparison on all four endpoints. Breaking the alignment of prior responses and activity reduced answer scores by 17.50 and 14.40 percentage points. A simple similarity rule that pooled both channels matched or exceeded answer performance. Checking predictions missed 60% and barely changed after shuffling. An exact copy of the fitted regression with copied inputs gave identical scores as required. This was a computational identity check, distinct from training a separate observer.

The result supports some prediction beyond fixed preferences. It does not show a learned distinction between the controlling body and its partner, independent Level 9, or subjective experience. The subset may also be harder for reasons unrelated to ownership. A future design should test whether enough information to distinguish the controllers survives the compressed history features.

## Reproduce

Use a clean copy of experiments/HCWM_32_314 and run the following.

```bash
JOBS=4 bash study324/run.sh
(cd study324 && sha256sum -c outputs.sha256)
```

In weights.npz each prefix full or preferences has suffix 0 for training means, 1 for scales and 2 for the fitted regression matrix. The three output columns combine with the constant, answer stake and check stake. The plus and minus stakes received equal weight. See study.py for the exact feature order and masks.
