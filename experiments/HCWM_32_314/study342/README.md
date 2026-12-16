# HCWM 3.42 | A state intervention reversed targeting on an unseen route

**Seven of eight tests passed.** Correct targeting was **93.03%** on the previously unseen route. Replacing just the learned scalar with one from the opposite fault reduced this to **6.97%**. A one-bit learner reached **93.00%**. The preregistered reward comparison with that simpler rule failed. **Independent Level 9 remains unverified.**

[Plan](PLAN.md) · [Registered tests](results/criteria.csv) · [Novel route](results/novel_route.csv) · [All routes](results/all_routes.csv) · [Eight cells](results/cells.csv) · [Verification and saved fits](RUN_LOG.md)

## What transferred

Forty fits learned from the observed success of copying one bit. They had seen tasks reusing the internal register, the external relay or neither, but never both. For task C, the agent had to judge whether to buy a check before learning the next route. The first goal required the parity of three bits. The scores below are for the withheld combination where both stages are reused. Each entry integrates the actual possible packet and outcome distributions. The learner selected the memory-only check in every fit.

| Condition | Correct targeting | Net points |
| --- | ---: | ---: |
| Optimal without testing | 50.00% | 64.875 |
| True-law ideal with a check | 93.04% | 78.956 |
| Learned scalar intact | 93.03% | 78.954 |
| Independent same-location donor | 93.03% | 78.954 |
| Independent opposite-location donor | 6.97% | 45.795 |
| Scalar clamped to its center | 50.00% | 62.375 |
| Both buttons pass through both channels | 50.00% | 62.375 |
| Direct payoff table | 92.90% | 78.905 |
| One-bit rule | 93.00% | 78.941 |
| Observer with the acquired evidence and readout | 93.03% | 78.954 |

The gain over optimal skip was 14.080 points against a 7.041-point threshold. The agent protected the right stage in 87.10% of memory faults and 98.97% of relay faults. Same-location donors preserved average performance. Opposite donors cost **33.159 points** (nominal paired 95% interval 33.157 to 33.161). Original port, costs, true fault, route and payoff law were held fixed. This supports a causal role for the scalar in the supplied decoder. That scalar was the only path for the result of the diagnostic to reach the action.

Against the direct table the learner gained 0.049 points (Holm-adjusted p = 0.029). Against the one-bit policy the gain was **0.0137 points**, nominal 95% interval −0.0175 to +0.0448, adjusted p = 0.190. This is insufficient evidence of superiority. It is not an equivalence test. Across all four routes the learner scored 83.157 points versus 82.783 for the one-bit controller, a descriptive comparison outside the primary population.

## Why one bit goes so far

This is a post-run deduction about the task. On the withheld route exactly one of the two components is faulty. Replacing the faulty one raises three-bit success by about 0.385 token. Replacing the healthy one has no effect before costs. The more probable fault always has at least half of the posterior mass, so protecting that component is worth more than the 0.05 fee.

For a memory-only check with k mismatches in eight bits, equal prior odds give the following likelihood ratio favoring a memory fault over a relay fault.

$$
\frac{P(k\mid\text{memory fault})}{P(k\mid\text{relay fault})}
=19^k\left(\frac{0.62}{0.98}\right)^{8-k}.
$$

The ratio is below one at k = 1 and above one at k = 2. It increases with k. Hence an ideal agent can protect memory for two or more mismatches and the relay otherwise. Once it has selected the right port it can carry **one bit** into this particular decision without losing any ideal targeting reward. Other masks can require different cutoffs. The empirical one-bit rival learned its button and threshold from outcomes across masks, without receiving the true rule.

## Scope and next step

The test demonstrates causal use of diagnostic evidence and transfer with an externally supplied way to combine known components. The design supplies the route masks, memory-only intervention, parity computation, one-dimensional representation and additive extrapolation. It leaves ordinary component tracking as a sufficient explanation. A strong next comparison would disclose the cost or purpose of protection only after the evidence has been stored. Require multiple distinct optimal responses to the same packet depending on the later goal. First calculate the exact loss of the best one-bit encoding relative to retaining the full evidence, with equal acquisition rights. Separating richer evidence from a generic channel model would still require a further test of the agent's own inference process.
