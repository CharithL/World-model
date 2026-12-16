# HCWM 3.43 | The agent used a distinction that one bit cannot preserve

**The learner earned 56.9609 net points against a mathematical one-bit ceiling of 56.5337.** Its advantage was 0.4272 points (nominal paired 95% interval 0.3640 to 0.4904), above the predeclared margin of 0.2308. All eight tests passed. All 13 outputs reproduced byte for byte. The optimal policy needs only three states. The same result holds for a matched external relay. **Independent Level 9 remains unverified.**

[Exact plan](PLAN.md) · [All binary partitions](bounds/partitions.csv) · [Fit protocol](FIT.md) · [All criteria](results/criteria.csv) · [Results](results/summary.csv) · [Replay and restart](RUN_LOG.md)

## Why timing matters

In [3.42](../study342/README.md), selecting the more likely fault was enough to choose a remedy on the new route. In this study the agent first decided whether to pay 2.5 points for eight reference bits. It committed its evidence to memory before learning which stage could be replaced and whether replacement cost 9 or 29 points. Its only subsequent decision was to accept or decline that offer. Both stages were required for the parity of three new bits. The learner had calibrated on single-bit copies without that combination of stages.

The exact calculation gives three different decision patterns after a memory-only test. The probability column comes from the simulator and was unavailable to the learner.

| Mismatches | Probability memory is faulty | Memory at 9 | Memory at 29 | Relay at 9 | Relay at 29 |
|---|---:|---|---|---|---|
| 0 | 2.50% | Decline | Decline | Accept | Accept |
| 1 | 43.53% | Accept | Decline | Accept | Decline |
| 2–8 | At least 95.86% | Accept | Accept | Decline | Decline |

**One mismatch changes the appropriate response without changing the more likely fault.** At zero or one, the relay is still more likely to be faulty. At one, either component is worth replacing cheaply and neither is worth replacing at the high price. This case accounts for 12.30% of purchased selective packets.

All nine counts have positive probability and each optimal action is strict. With two messages, at least two different rows must share a response to all four offers. The [best partition](bounds/ports.csv) groups zero and one together. Enumerating all 256 partitions up to exchanging the bit labels, including non-monotone ones, establishes the ceiling even with optimal purchase and readout. Three messages implement every row exactly. When the offer arrives before storage, the agent can simply save its chosen action in one bit. The exact timing penalty is **0.4615 points**.

## What the learner did

Across 40 independent fits with 131,072 calibration trials each, 39 selected the informative test and reproduced all 12 decisions for zero, one and two mismatches. Seed 32 skipped. Eight fits achieved the full optimum over all nine counts within numerical precision. Every fit was included. Expected scores integrate every possible record, offer and fault after fees. The CSVs use tokens, with one token equal to 100 points.

| Method or intervention | Mean net points |
|---|---:|
| True-law optimum, three messages or unrestricted | 56.9953 |
| Learned scalar, intact | 56.9609 |
| Learned action stored after seeing the offer | 56.9609 |
| Force the informative test, learned readout | 56.9920 |
| Fitted three-message rule | 56.7761 |
| Direct outcome table | 56.7095 |
| Best possible late one-bit policy | 56.5337 |
| Substitute the scalar for zero when the result is one | 56.5109 |
| Fitted binary rule | 56.1327 |
| Optimal skip | 55.7431 |
| Clamp learned state to its center | 53.3056 |
| Both ports pass through both stages | 48.9379 |

Replacing only the one-mismatch state by the zero-mismatch state cost **0.4500 points** (95% interval 0.4267 to 0.4733). Purchases, costs, offers, fault location and decoder were fixed. This isolates use of information within the strongest binary grouping. The test concerns the supplied decision pathway. It cannot establish that the agent invented the memory format.

## Why the three-state comparison needs care

The learned scalar outscored the fitted three-message policy by 0.1848 points (Holm-adjusted p = 0.00674). A descriptive check of the [individual fits](results/seeds.csv.gz) shows how. The three-message policy skipped seven times, the scalar once. In the 33 fits where both bought the selective test, the three-message policy achieved the theoretical optimum every time. The scalar averaged 56.9927 there. The overall advantage came from acquiring information more often. There is no need for more than three terminal states in this task.

The external mirror exchanges stage identities throughout calibration and evaluation. It reproduced the internal result exactly as required by symmetry. The two versions share data and count as 40 independent fits in total. Generic inference about an unreliable component remains a sufficient explanation. The architecture, diagnostic access, state bottleneck, planner and additive route extrapolation were supplied.

## Next unresolved question

For a separate 3.44 proposal, hold acquisition identical across learners, compare learned memory with the optimal three-message encoder, and require at least four distinct optimal response patterns before fitting. To address self-specificity, independently vary the reliability of the agent's own inference operation while keeping an external channel matched. Establish which observations or interventions can distinguish them before making any claim of independent self-modelling.
