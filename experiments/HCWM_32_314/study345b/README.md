# HCWM 3.45B v2 | Memory helps, but the learner often finds the change too late

**26 of 32 tests passed. Three of five claim groups passed. The full experiment failed its acceptance rule.** The learner exceeded both reward targets and all six equal-information utility comparisons. Blocking memory impaired early recovery in both directions. It did not reliably discover the right pair on its first encounter. In the most difficult transfer it earned less than the global reference.

[Prospective plan](PLAN.md) · [All 32 decisions](confirm/tests.csv) · [Models](confirm/models.csv) · [Discovery](confirm/discovery.csv) · [Forks](confirm/forks.csv) · [Decomposition](confirm/decomposition.csv) · [Data guide](DATA.md) · [Run record](RUN_LOG.md) · [Restart](RESTART.md)

## Decision table

| Group | Passed | Interpretation |
|---|---:|---|
| Performance | 2 / 2 | C and C★ passed the frozen 3.45A thresholds |
| Discovery and transfer | 2 / 7 | Only T1 and T3 reward passed |
| Selective retention | 6 / 7 | All control rates and stable loss passed. Correct durable creation failed |
| Utility | 6 / 6 | Beat all six registered unassisted comparisons on C★ |
| Early causal recovery | 10 / 10 | Access improved early recovery in both directions |

Tests **3, 4, 5, 6, 8 and 10 failed**. All estimates use independent paired lifetimes. Means and exact proportion bounds are one-sided at 99.84375% per endpoint. Secondary unadjusted intervals and bootstrap checks are in the decision table. Confirmation includes 13,824 lives with 15,174,991,872 scored decisions before calibration and interventions. The development control screen passed. All 32 tests were retained.

## Reward and discovery separate

| Environment | Gain over restricted reference | Adjusted lower bound | Exact pair by 32,768 decisions | Kaplan–Meier median |
|---|---:|---:|---:|---:|
| C, global reversal | +0.51681 | +0.50187 | — | — |
| C★, 0 ↔ 4 | +0.10003 | +0.09533 | 812 / 2,048 (39.65%) | 33,536 |
| T1, 1 ↔ 3 | +0.07924 | +0.06759 | 144 / 512 (28.13%) | 35,584 |
| T2, 2 ↔ 3 | −0.10523 | −0.11396 | 8 / 512 (1.56%) | 128,768 |
| T3, 0 ↔ 5 | +0.04556 | +0.03873 | 120 / 512 (23.44%) | 39,680 |

The C and C★ targets were +0.30460 and +0.07043 points. C uses selective distrust. C★ and transfer use the best regime-informed global direction with selective abstention. All four discovery lower bounds needed to exceed 50%. Correct durable creation reached 792 / 2,048 (38.67%, adjusted lower 35.51%). The first-period discovery estimates count early endings as failures. Medians treat termination as censoring, so the two statistics answer different questions. In particular 66.4% of T2 lifetimes were censored.

C★ eventually reached exact discovery within the first altered period in 72.22% of lives. Even limiting the analysis to first periods lasting at least the deadline gave only 46.48% timely discovery. Ignoring count 8 alone gave 42.29%. Neither sensitivity removes the failure. The L3 tracker given the correct pair reached 84.42% early discovery and +0.10211 C★ reward. Its gain was numerically close to L6's. No equivalence test was performed.

T2 is a warning against interpreting a brief correct forecast as reliable knowledge. L3 reached the right action pattern in 84.77% of T2 lives but scored −0.05311. The same threshold can be crossed transiently. Four snapshots span a single policy update interval in v2, so they need not represent four independent revisions. L6 stored an alternative at some point in 96.88% of T2 lives. It lost 0.08859 points on the altered pair during changed periods alone. In the [pilot](pilot/pilot.csv) even the detector given exact changed probabilities crossed the original pilot cutoff early in only 33.20% of T2 lives. That diagnostic used the lower calibration cutoff, not the locked L6 threshold. It establishes neither an impossibility nor an upper limit on other procedures.

## What improved on C★

The controlled comparison within v2 is more informative than the numerical change from the external v1 review. The independent implementation, streams, policy classes and timing differed. We cannot assign all of that difference to one mechanism.

| L6 contribution | Ordinary | Altered | Lifetime |
|---|---:|---:|---:|
| Seven unaffected readings | −0.00105 | −0.00492 | −0.00597 |
| Affected pair | −0.02065 | +0.12665 | +0.10600 |
| Total | −0.02171 | +0.12173 | +0.10003 |

At the primary price, C★ L6 earned 88.33332 net points against 88.23329. L6 exceeded the independently tuned overwrite by 0.08461, matched overwrite by 0.12457, reset by 0.07720 and L4 by 0.07015. The independently tuned overwrite located the pair early in 58.40% of lives and gained only 0.01542. Speed and lifetime usefulness can pull in different directions.

In descriptive single changes with locked settings, freezing estimates yielded +0.09026, forcing the short slope before promotion +0.09104, rescaling the unselected entries −0.04369, and limiting the proposal to a single 8-batch horizon −0.20391. These stress tests change which estimates and decisions the learner carries forward on identical evidence. They do not compare independently optimized alternative architectures. At the higher sure price 0.885 the L6 advantage shrank to +0.00741.

## False structures and memory

Across 2,048 lives per control, any durable creation occurred in 6 A, 7 B, 1 C, 10 D and 0 E lives. The highest observed proportion was 0.49%. The largest adjusted upper limit was 1.14%, below the 10% limit. The stable-A loss was 0.00279 points, adjusted upper 0.00334, below 0.020.

| C★ return | Events | Archive available | Correct before return | Intact advantage over blocked access | Intact advantage over reset |
|---|---:|---:|---:|---:|---:|
| Ordinary | 8,196 | 7,738 | 6,831 | +0.74958 | −0.01628 |
| Learned alternative | 7,204 | 6,770 | 5,843 | +0.50758 | +0.54705 |

Effects are points per decision over early windows, averaged by lifetime. Reset contrasts are descriptive. Access tests use sham copies that matched intact behavior. The original calibration is itself enough for a rapid reset. The difference on the later alternative is the more informative observation. Missed returns remain in the measurements.

The nearest unaffected edit matched the targeted edit's size in just three windows per direction. The average unaffected displacement was below 0.0006 versus about 0.130 for targeted edits. The random and closest controls were often effectively inert. The blocked-access and matched overwrite tests supply additional evidence of benefit, while the deletion results alone cannot isolate location specificity. Blocking retrieval still allows the evidence score to inhibit refinement.

## What remains open

L6 has a protected original and room for one learned alternative. After the first commitment it can refine selected entries but cannot change which entries it selected. The evidence supports a reward advantage and a causal benefit of access in this supplied architecture. It falls short of the preregistered claim of correct reuse. Independent Level 9 remains unresolved.

The next question is whether allowing the learner to reconsider its chosen entries improves T2 while protecting the stable readings. A future design should distinguish transient hits from sustained correct forecasts over several actual updates and isolate the contribution of late revision. Keep these results and deadlines unchanged. No subsequent experiment is authorized by this report.
