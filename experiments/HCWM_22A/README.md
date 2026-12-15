# HCWM 2.2A | Can a shortcut pass the passive fault test?

**Yes. A rule that remembers one bit scores 94.86 net points in expectation.** It asks whether any error occurred at delay 0 or 1. If so it picks the input remedy. Otherwise it picks the retention remedy. On the exact histories used in 2.2, this rule scored 95.13 and the original Bayesian observer scored 67.21. The ranking reverses when faults can switch.

**Decision.** Retain the original probe for historical comparison only. Use the controlled contrast, realistic switching histories and free play together for future studies. The original score alone cannot distinguish broad fault inference from the use of one cue. The audit ran no training. It does not tell us why the evolved agents scored poorly.

[Pre-run protocol](PLAN.md) · [Execution and replay](RUN_LOG.md) · [All data](results/) · [Original study](../HCWM_22/README.md)

## What the generator changed

In 2.2 a history contains 12 forced accepts. Both branches have four errors on the same delay schedule. The generator requires at least four delays of 2 or 3. It puts the retention errors at the four longest delays and scatters the input errors uniformly. A retention error at 0 or 1 is therefore impossible in the test.

In the actual simulator, background noise and the retention mechanism give error probabilities of about 3%, 28%, 53% and 78% across delays. In the confirmation sample, **62.12%** of 12-accept histories under a constant retention fault had at least one error at delay 0 or 1. Even with the original schedules and exactly four errors, the figure was **48.96%**. Breaking the shared random tie order separately left the shortcut score unchanged.

For a schedule with L high delays, the chance of all four input errors falling on high delays is C(L,4) / C(12,4). The shortcut always gets the original retention branch right. Its paired net is therefore one minus that ratio in expectation. Averaging over eligible schedules gives 94.86 points. A rule that checks whether all error delays are at least as long as every success delay achieves the single-history ceiling of 99.07. Both calculations are in [exact.csv](results/exact.csv).

## What changes when the evidence changes?

Confirmation panel, immediate decision at delay 3, **net points**. Correct remedy earns +1, opposite remedy −1, accept 0. Average each fault separately, then average the two and multiply by 100. Zero is neutral. Only for policies that always name a fault does accuracy equal (100 + net points) / 2 in percent.

| Rule | Original | Real noise, four errors | Constant fault | Switching faults | Matched high delays |
|---|---:|---:|---:|---:|---:|
| Any error at 0 or 1 | **94.96** | 46.00 | 31.38 | 21.74 | 0.00 |
| Any error at 0 | 75.11 | 69.02 | 63.70 | 40.69 | 0.00 |
| Only the last trial | 16.72 | 11.75 | 12.71 | 11.34 | 0.00 |
| Errors at longest delays | 99.16 | 24.38 | 25.72 | 16.48 | 10.87 |
| Static likelihood ratio | 84.69 | 74.34 | 76.27 | 47.79 | 5.73 |
| Bayesian filter, name a fault | 82.24 | 71.66 | 73.14 | **50.85** | 5.03 |
| Same filter, choose by payoff | 67.36 | 63.01 | 63.02 | 44.47 | 2.08 |

The first four columns all force acceptance during observation. The third drops the schedule and error-count restrictions. The fourth restores switching and uses the state on the query trial. The fifth isolates a narrower effect and has a different ceiling. No policy sees its partner's history.

The original observer maximizes immediate expected payoff, which allows acceptance. The classifier uses the very same beliefs and always chooses between the two faults. With switching, the payoff policy bought a remedy on 24.64% of healthy probes. The two-class rule bought one on every healthy probe. Fault discrimination and useful decisions need separate scores.

### Registered contrasts

Each panel used 24 independent blocks of 2,048 cases per condition. Intervals are paired 95% percentile bootstrap intervals over blocks. They measure simulation uncertainty under the specified generators. Both panels used the same code and there was no tuning between them.

| Gap-0 test, net points | First sample | Confirmation |
|---|---:|---:|
| Original short rule minus payoff observer | 27.76 [27.44, 28.10] | 27.60 [27.15, 28.05] |
| Short rule loss from replacing sorting with real noise at fixed count | 48.98 [48.52, 49.47] | 48.96 [48.50, 49.45] |
| Matched likelihood rule | 5.70 [5.47, 5.95] | 5.73 [5.50, 5.96] |
| Switching Bayesian classifier minus short rule | 29.11 [28.04, 30.19] | 29.11 [27.91, 30.40] |

All registered criteria held. Every symmetric null was exactly zero. All 26 shuffled immediate intervals were inside the planned ±3 points. A few nominal intervals excluded zero, including the confirmation payoff observer at 0.75 [0.20, 1.30]. These unadjusted checks support the stated tolerance. They do not establish perfect absence of bias. [Contrasts and nulls](results/contrasts.csv)

### What the matched test measures

The two histories have the same error on every trial, the same delay counts, identical short-delay events and an identical final observation. Only the placement of delays 2 and 3 among earlier high delays can vary. The short rules, last-event rule and delay-blind controls score exactly zero. A positive score detects sensitivity to the remaining association. The sorting rule actually beats the static likelihood rule here.

**Post hoc calibration.** The conditional comparison discards much of the evidence the static rule was designed to use. Given the matched observations, the maximum expected single-history net is **26.92**. A simple rule gets **26.62** by choosing retention when the fraction of errors at delay 3 exceeds that at delay 2 among the first 11 events. Sorting gets 10.93 and static likelihood 5.78 in expectation. The near-ceiling rule uses a comparison of counts. Even outstanding performance here would leave the internal mechanism open. These are exact calculations made after the registered run, not fresh model scores. [Derivation](CHECKS.md) · [Verification](checks.txt)

## How often does the test arise in free play?

In 49,152 normal confirmation lives the Bayesian observer made **761,337** decisions at delay 3 while alive. Of those, 70,310 followed 12 consecutive accepts. Only **10** also met the original schedule gate and four-error requirement. None of those ten had all errors on the longest delays. The first sample gave 13 qualifying histories in 762,428 decisions, again with zero top-sorted cases. These frequencies depend on policy. Always accepting gave 38,545 qualifying histories in 510,047 confirmation decisions. The evolved agents' visitation rates are unknown.

| Policy | Mean lifespan, normal | At 75% fault strength |
|---|---:|---:|
| Oracle with state access | 91.77 | 91.77 |
| Bayesian payoff observer | 61.99 | 68.65 |
| Cycle on error | 49.43 | 53.62 |
| Stay/switch | 45.16 | 46.21 |
| Rolling delay-0 rule | 43.50 | 50.45 |
| Rolling delay-0-or-1 rule | 43.43 | 50.62 |
| Same rolling rule ignoring delay | 41.18 | 48.01 |
| Always accept | 41.52 | 57.07 |

The rolling policies accept until an accept error occurs within the last 12 trials. They then pick a remedy using that window. The delay-0-or-1 version gained 2.25 steps [2.00, 2.50] over its delay-blind version and trailed cycle by 6.00 [5.82, 6.18] under normal faults. This is one way of deploying the rule. It cannot bound all possible policies using that cue. A separate check with the original lifespan function reproduced both the old and fresh figures on their respective scenes. [Play results](results/play_summary.csv)

## What remains true about the 2.2 agents?

The published immediate scores at 150 generations remain 2.99 points for full recurrence, 4.34 for supplied signatures and 2.05 for bandit. Wiping recurrence leaves the full arm at 2.53. At 600 generations the intact scores are 1.55, 5.46 and 6.25. The archived observer falls from 67.21 to 19.69 after three extra successes at delay 0 while the short rule stays at 95.13. These new outcomes change the evidence as well as adding elapsed time.

The original repository has [per-member outcomes](../HCWM_22/passive.csv) but no saved 2.2 genomes. These are archival comparisons. No evolved controller was retrained or scored on new histories. Low performance establishes weak expression on that probe. It cannot settle whether the agents encoded fault information elsewhere, or why evolution selected their behavior.

For a subsequent study, preserve weights and trial-level actions. Report switching discrimination against the delay-0 rule and matched sensitivity against the high-delay count comparison, along with nulls, healthy remedy purchases and survival. Keep mechanism claims separate from those behavioral findings.

## Reproduce and inspect

From this directory in a fresh checkout with the sibling HCWM_22 directory, use the toolchain recorded in the [run log](RUN_LOG.md).

```bash
bash run.sh replay
(cd replay && sha256sum -c ../results/outputs.sha256)
bash check.sh replay
```

The registered outputs contain seed-level action counts in [scores.csv](results/scores.csv), exposure and error counts in [histories.csv](results/histories.csv) and live totals in [play.csv](results/play.csv). In scores, h/i/m stand for healthy/input/retention and 0/1/2 stand for accept/resample/rehearse. The full [diagnostic summary](results/diagnostic.csv), [history summary](results/history_summary.csv) and [archival comparisons](results/historical.csv) use fractions for rates and net scores. In the historical file test codes 0–3 mean normal, weaker faults, traces off and recurrent state wiped. A separate clean replay reproduced all nine CSVs byte for byte.
