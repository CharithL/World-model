# HCWM 3.20 | Learning which controller and map to use

**The selector learned the association.** After 16 history steps with reliable movement feedback, it identified the active controller and the matching map together on **98.85%** of held-out episodes, with a nominal 95% interval of **98.00–99.70%**. It passed all 20 prespecified clean-feedback criteria. Independent emergence of an integrated reflective self-model remains unverified.

[Original plan and code](https://github.com/CharithL/World-model/commit/c0d4cccfbfa49e1feb299b2844bb52a905f597d3) · [Corrected executable revision](https://github.com/CharithL/World-model/commit/bdbc4375df8d97c5a6b65d1f9fae189ddf0d21f9) · [Run log](RUN_LOG.md) · [Weights and per-run results](checkpoint.zip)

## What changed since 3.19

The earlier system was told which map went with each body. It also used a rule matching the visible movement to the active channel. Here the simulator independently shuffled the two streams and the two maps each episode. A network learned to select one of four combinations from past commands, predicted and observed answers and checks, and the present movement signal. The network never received the assignment labels or a target naming the active controller. Its loss used the scalar payoff on acting trials. The selector committed to a combination before it saw the candidate payoffs for the new decision.

We trained on four pairs, using 16,384 acting returns. We tested on eight different pairs with 8,192 episodes each, or 65,536 unique evaluation episodes. The same episodes were scored with clean and noisy movements. The new selector had never trained on these bodies. Their two calibrated maps were supplied from 3.19.

## Which information mattered?

| Past steps available | Correct map given the active channel | Both channel and map correct |
|---|---:|---:|
| 0 | 50.00% | 49.76% |
| 1 | 77.43% | 72.49% |
| 4 | 91.14% | 89.08% |
| 16 | 98.95% | 98.85% |

For map-only scoring, the evaluator compared the two scores for the true channel. The model did not receive that channel label. Without history, a clean movement can identify the active channel but leaves its map ambiguous, explaining the roughly 50% reference. These are history truncations of the same frozen selector, not four independent fits.

Shuffling the realized answer and check histories across episodes reduced joint identification to **50.23%**. Conditional map accuracy under this shuffle remained **65.32%**, so the control did not eliminate all usable information. Candidate order reversal preserved the corresponding choice. The network achieved **97.91%** joint accuracy on the first decision after an actual switch.

## Choice quality on disagreements

Each row concerns episodes where the two controllers disagreed only on the named event. Accuracy scores the decision to act or take the outside payoff. The check query uses the common answer as its goal. The trained direct policy received the same evidence and candidate margins and predicted a scalar decision. The known-pairing policy had the true map association and used command matching.

| Task | Event | Cases | Learned selector | After a switch | Direct policy | Known pairing |
|---|---|---:|---:|---:|---:|---:|
| Majority | Answer | 4,715 | 94.02% | 92.54% | 74.97% | 95.09% |
| Majority | Check | 9,775 | 89.39% | 89.30% | 63.49% | 89.92% |
| Parity | Answer | 5,618 | 86.14% | 85.64% | 69.57% | 86.85% |
| Parity | Check | 9,141 | 87.41% | 87.65% | 64.07% | 87.94% |

Forcing the other map after selection, with the selected channel unchanged, reduced clean choice accuracy to 28.53–42.19%. The direct policy was 16.57–25.90 percentage points behind the selector. This comparison applies to the tested direct architecture. It cannot rule out other direct policies.

## Failure boundary

When 20% of movement signals were independently flipped, the conditional map score remained 97.93%, but correct channel identification fell from 99.88% to 79.96%. Joint accuracy was 78.37% [77.28, 79.46]. Decision accuracy ranged from 70.95% to 75.07%. The evidence points to reliance on current movement for channel selection. No noisy-feedback pass criterion was specified.

The simulator still provides two calibrated models, the four candidate combinations, the consequences that are visible, and a rule for computing utility from each candidate. With two distinct opposing motor commands, a clean signal is particularly informative. This study demonstrates learned assignment among supplied alternatives. It does not establish discovery of the alternatives, persistent self-identity, or subjective experience.

## Audit and replay

- [Identification intervals](identification_summary.csv) and [eight pair means](identification_pairs.csv)
- [History intervals](history_summary.csv) and [pair means](history_pairs.csv)
- [Decision intervals, controls and pass criteria](choices_summary.csv) and [pair means](choices_pairs.csv)

All reported means give equal weight to each evaluation pair. Four matched initializations were averaged within pair. Nominal two-sided 95% Student intervals use eight pair means, conditional on the training sample, without multiplicity correction. The fixed and random control thresholds and joint identification thresholds are in [the plan](PLAN.md). All seed-level rows and training losses are in the checkpoint. No seed was selected for reporting.

Run from the parent directory with the parent Python requirements installed. A clean rerun reproduced all six CSVs and the checkpoint byte for byte.

```bash
bash study320/run.sh
(cd study320 && sha256sum -c outputs.sha256)
```

The checkpoint contains four selector and four direct-policy NPZ files, their loss traces, and three replicate tables. Load a selector with `Policy.load(path)`, or a direct network with `Policy.load(path, direct=True)` from study320.selector. Keep the original 3.19 maps for candidate predictions. Optimizer state is not included.
