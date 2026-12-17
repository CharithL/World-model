# E-V | New preferences do not separate the reward strategy

**16/16 frozen payoff models passed the exhaustive utility test.** Their linear extension made zero errors over 75,497,472 decisions. Worst absolute hit-score error was 7.37 × 10⁻⁹, below 10⁻⁶. The largest error in the pre-cost utility difference was 8.57 × 10⁻⁹ or less. [Summary](results/summary.json) · [Every seed](results/seeds.json) · [Plan](PLAN.md) · [Replay](RUN_LOG.md).

| Rewrite price | Mean accuracy, linear extension | Mean accuracy, favorite only |
|---|---:|---:|
| 1/8 | 100% | 86.03% |
| 3/8 | 100% | 90.68% |
| 3/4 | 100% | 90.68% |

The control receives goal-conditioned payoffs in training. Querying it for four different goals recovers a basis for action utility. The experimenter supplied linear recombination. This is enough to behave optimally on the tested rankings without an explicit decoded memory address. A full vector of these scores is itself equivalent to a distribution over reader actions. The result does not prove an absence of representation. It rules out identification by utility transfer alone. These are dependent calculations over the same 16 fits, with O irrelevant at fixed W and M. No fresh confirmation.

## Why the E-U removal score failed

The [exhaustive counts](results/bounds.json) predict **both scores exactly for every seed**. With four uniformly weighted addresses and all 256 maps, any constant fallback preserves 90.625% of comparisons even with a perfect reader. For two of four initial addresses the fixed fallback is neither the original nor the +1 address. For those two, the probability that the donor collides but the fallback differs is 1/4 × 3/4. Hence damage is 3/32 overall. The donor can preserve an output by coincidence even when the output genuinely depends on the removed variable.

The best map-aware replacement without access to the removed address reaches 97.65625%. On 24 maps at least one loss is unavoidable. This is an oracle within the stated replacement class. It does not repair E-U. Check 12 remains failed for all 16. The criterion mixes collateral damage with disruption of an intended dependency. Any future study must state precisely what its removal does and retain the original test.

No evidence here identifies reflective agency or consciousness. Level 8 remains open.
