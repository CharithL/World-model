# HCWM 3.45E-E | Repair learned from chosen-action consequences

**Sixteen of 20 criteria passed.** The selected neural learner found the exact anonymous pair in all 32 fresh seeds and averaged **99.90% accuracy on withheld combinations** after learning from only the reward of its selected action. A direct state-action table reached 59.38% on the same withheld panel. A factorized reward model and privileged copy rule both reached 100%. The result establishes narrow acquisition and compositional transfer in this supplied circuit. It does not establish Level 8.

[Prospective protocol](PLAN.md) · [All decisions](results/gates.csv) · [Per-seed policies](results/scores.csv) · [Channel screens](results/selection.csv) · [Parameters](results/weights/) · [Replay](RUN_LOG.md)

## Main results

All values below are means across seeds 200–231. Accuracy is the fraction of repair choices matching the action with the larger exact payoff. Regret is the lost token value per decision.

| Policy | All accuracy | Withheld accuracy | Withheld regret | Memory-edit accuracy | World-edit accuracy |
|---|---:|---:|---:|---:|---:|
| W and P only | 70.33% | 64.82% | 0.154134 | 70.33% | 70.23% |
| Random pair | 71.27% | 66.09% | 0.149209 | 71.28% | 71.23% |
| Selected pair | **99.91%** | **99.90%** | **0.000251** | **99.91%** | **99.91%** |
| All eight channels | 99.77% | 99.70% | 0.000751 | 99.76% | 99.76% |
| Factorized reward model | 100.00% | 100.00% | 0 | 100.00% | 100.00% |
| Direct state-action table | 89.84% | 59.38% | 0.195313 | 89.84% | 77.60% |
| Privileged copy rule | 100.00% | 100.00% | 0 | 100.00% | 100.00% |
| Priced mismatch | 84.38% | 84.38% | 0.117188 | 84.38% | 84.38% |

The selected network's worst seed was 224, with 99.13% withheld accuracy and 0.002170 token regret. The remaining seed means ranged up to 100%. Its write rate was 46.87%, close to the ideal 46.875%.

## What was acquired

- The residual screen selected both true memory channels in 32/32 seeds. No singleton crossed the threshold. It admitted nothing after conditional reward shuffling or when memory always matched the world.
- Access to the pair improved overall action accuracy by 29.58 percentage points over the continued locked network. The learner composed familiar components on full states absent from fitting.
- Increasing the memory by one or changing the world preserved 99.91% action accuracy. Rekeying the two channels without changing content altered 0.174% of actions. Changing the nominated nuisance channel altered none.
- The direct table was perfect on seen combinations and collapsed on the withheld panel. This separates the neural and factorized results from direct state-action memorization.

One random control in seed 224 happened to draw the exact true pair from 28 possibilities. It therefore matched the selected access and prevented a 32/32 gain over random. The registered population criterion still passed at 31/32. The seed and its parameters remain included.

## Why the stronger interpretation failed

Four specificity criteria failed in every seed.

1. Giving the recurrent network all eight channels was almost as effective as selecting two. The selected learner gained 0.20 percentage point on withheld cases, below the registered five-point requirement.
2. The factorized model reconstructed the reward law perfectly from the same selected-action feedback. It was told the additive decomposition and action semantics, so this is evidence for a simpler structured alternative rather than a capacity-matched comparison.
3. A privileged rule that decoded and copied the stored content was perfect. The task therefore rewards knowledge of content and reader mapping without requiring the learner to represent the source as itself.
4. Raw centered reward and C1 residuals ranked all 36 candidates identically. Prediction subtraction made no distinctive contribution under this balanced conditioning.

The intervention results demonstrate causal use of the admitted channels. They do not identify a uniquely reflective representation. The experiment supplied memory encoding, keep and overwrite semantics, reader laws, payoff and an exploration schedule. An otherwise identical external device would support the same learning.

## Scientific decision

Criteria 1–12 jointly passed, supporting the preregistered narrow conclusion. A generic two-step value learner acquired a highly accurate repair policy from selected-action consequences and transferred to new combinations. Criteria 13–16 also showed that a structured factor model was perfect and that the neural learner strongly exceeded direct table lookup.

Criteria 17–20 block a Level 8 claim. The most informative next test should separate *causal source identity* from content. Present two statistically matched representations, one connected to the organism's downstream reader and one external. Permit controlled interventions that can reveal the causal connection. Test whether a learner discovers which source is its operative memory and transfers after the connection changes. Retain a generic causal learner and a content-copy controller as controls. First establish mathematically that passive observation cannot solve the matched condition and that intervention has positive value.
