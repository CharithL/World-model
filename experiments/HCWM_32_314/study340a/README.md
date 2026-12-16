# HCWM 3.40A | How much could remembering the failure type earn?

**Skip 3.40B under the registered rule.** A full-history policy could gain at most **0.162 points per decision** over an achievable merged policy in the primary world. That is below the 0.50-point cost-effectiveness threshold set before execution. The calculation concerns a single port, known physical laws, a particular outage process and repeated decisions. It places no universal limit on the value of diagnosing failure.

[Protocol](PLAN.md) · [Planning bounds](results/bounds.csv) · [Controller values](results/controllers.csv) · [Decision](results/decision.txt) · [Reproduction](RUN_LOG.md)

## What that number means

The finer full controller earned 73.627 points and the merged controller earned 73.545. Even an optimal history-dependent policy with the same observations could earn at most 73.706 by the numerical bound. The extra value of distinguishing sham from repeat is positive for these two implementations. Its ceiling against the achieved comparator is small. The calculation integrates over all possible observations and lifetimes, so there is no seed uncertainty. Grid approximation affects attainable scores and bound tightness. The [method](PLAN.md) explains the convexity argument and the limits of floating-point precision.

| Mean duration | Spending | Full minus merged, points | Upper bound on advantage |
| ---: | --- | ---: | ---: |
| 64 | Free | +0.037 | 0.051 |
| **256** | **Free, primary** | **+0.083** | **0.162** |
| 768 | Free | +0.114 | 0.489 |
| 64 | Equal expected purchases | +0.060 | 0.112 |
| 256 | Equal expected purchases | +0.200 | 0.309 |
| 768 | Equal expected purchases | +0.268 | 0.780 |

These are the 1,225-state results. The 325-state primary bound was 0.187. The matched arm averages 1,152 purchases over 3,072 decisions. The bound under long outages and matched spending leaves room for a larger effect. Under unexpected permanent failure with baseline duration 256, both free policies spent too much and earned less than never testing. The full policy lost 0.209 points and the merged policy lost 0.487 relative to never buying.

## What we learned about evidence

- [One-step comparison](results/one_step.csv). Across the probability grid the optional value changed by at most 1.55 × 10⁻¹⁴ points. When buying is compulsory, the difference reached 1.2385 points conditional on the ordinary observation at zero live probability. The published 3.39 exchange included exploratory purchases.
- [Evidence per retest](results/evidence.csv). State codes 0, 1, 2 mean live, sham and repeat. With live as truth and acting as if live, the expected log evidence equivalents were 6.22 purchases against a repeat and 118.29 against a sham. Fixing the action to protect the sensor improved the latter to 86.70. Leaving both stages unprotected required 974.69. These quantities are conditional information rates converted to purchase counts. They do not measure first detection time.
- The next question is whether an agent can distinguish a faulty memory from an external channel, including when either one can be shared or private across tasks. Independent Level 9 remains unverified.
