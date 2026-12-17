# HCWM 3.45E-F | Causal source identity is measurable by intervention

**All ten exact checks passed.** Passive data cannot identify which of two statistically matched representations controls the downstream reader. One controlled perturbation identifies it exactly and can improve repair reward substantially. A generic causal probe-and-update rule reaches the same optimum, so feasibility does not by itself establish Level 8.

[Prospective design](PLAN.md) · [All 128 states](results/states.csv) · [Probe-price frontier](results/prices.csv) · [Ten checks](results/checks.csv) · [Replay](RUN_LOG.md)

## Exact limits

X and Y have identical uniform distributions. The hidden causal selector does not affect the visible world or either source. Passive observations therefore have likelihood ratio one and leave the posterior at one half.

| Quantity | Exact | Decimal |
|---|---:|---:|
| Passive source accuracy | 1/2 | 0.500000 |
| Probe source accuracy | 1 | 1.000000 |
| Passive optimal repair reward | 47/128 | 0.367188 |
| Oracle reward with free source identity | 5/8 | 0.625000 |
| Passive regret | 33/128 | 0.257812 |
| Content-only rule reward | 41/128 | 0.320312 |
| Content-only regret | 39/128 | 0.304688 |

The content-only rule knows W, X and Y and all equality relations. It cannot determine which source its write will affect downstream. This separates causal identity from content access in the finite task.

## Value of intervention

The active policy probes only when the expected value of knowing the source exceeds price.

| Probe cost | Active reward | Gain over passive | Fraction probed |
|---:|---:|---:|---:|
| 0 | 5/8 | 33/128 | 15/16 |
| 1/64 | 625/1024 | 249/1024 | 15/16 |
| 1/32 | 305/512 | 117/512 | 15/16 |
| 1/16 | 145/256 | 51/256 | 15/16 |
| 1/8 | 65/128 | 9/64 | 9/16 |
| 1/4 | 7/16 | 9/128 | 9/32 |
| 1/2 | 47/128 | 0 | 0 |

At zero price, 1/16 of states already have the same optimal action under both source identities, so probing has no value there. At cost 1/8, intervention remains worthwhile only in the 9/16 states where neither source matches the world. Contingent probing weakly exceeds always probing at every registered price.

## Interpretation

The assay fixes the identifiability problem that blocked passive self-versus-world judgments in earlier experiments. The fix is additional causal evidence, not an extra level of controller. Perturbing a nominated representation and observing whether the downstream reader changes tells the learner which source is connected.

Three limitations constrain the claim.

1. The intervention target, temporary restoration and change readout are supplied.
2. The hidden selector merely labels a causal connection. Nothing in the observations identifies the connected source as self rather than an external service wired into the same reader.
3. A generic causal rule reproduces the optimum exactly. It probes when information value exceeds cost, updates the source bit and uses the corresponding repair action.

The result justifies a neural E-G that asks whether a learner can acquire this policy from selected probe and repair outcomes, transfer after the operative source changes, and beat passive and content-copy controls. The generic causal learner must remain a primary comparator. Success would establish learned causal self-monitoring within the supplied architecture. A Level 8 interpretation would still require evidence that the system learned the relevant source as part of its own model rather than merely as a controllable hidden cause.
