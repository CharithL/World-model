# HCWM 3.45E-C | Can learned routing rescue transfer?

**Prospective follow-up** · Parent [9ae21d5](https://github.com/CharithL/World-model/commit/9ae21d5dcec595a838418fdbaf4df6d988b94e07) · [Run instructions](README.md)

## Motivation and boundary of inference

In [E-B](../study345eb/RESULTS.md), the search identified the right two channels on all seeds. The monitor then changed 47.02% of its reader answers when only the world changed. A table that could choose different sources for different questions transferred perfectly. We test whether that choice also helps a neural monitor use memory without interference. This is a new intervention inspired by E-B outcomes. It cannot confirm a uniquely metacognitive mechanism. An ordinary table remains a direct alternative.

The operative contrast compares access to the same admitted channels in one mixed state with learning to select a state for each late cue. We supply the source masks and the rule for choosing between them. The monitor learns the binding to the cue. Successful separation would make some invariances architectural. The question is whether it chooses the right separation from feedback and then predicts unseen combinations. An identical external reader would be observationally indistinguishable.

## Locked common procedure

Use fresh seeds 100–131, each paired across arms. Use the exact [E-B task, sampling law, optimizer, random roles, search, interventions and accuracy definitions](../study345eb/PLAN.md), with no imported data or weights. The five imported source files are pinned in [dependencies.sha256](dependencies.sha256). There is one active search and no repeat of E-B's two selection controls. No peeking, rerolls, model choice on test, exclusions or stopping for performance.

Each seed trains the actor on a masked binary button payoff for 800 steps. Reader A implements the memory and reader B a random derangement, subject to learning errors. Score against actual frozen responses. Fit the world-only initial monitor for 400 steps. The common search examines eight anonymous channels and 28 pairs from conditional payoff residuals on split 11 and 12, confirming the winning admission on split 13. As E-B showed, the centered raw payoff has the same ranking. No reward is available on untried buttons within a trial.

Each of splits 10–13 has 6,912 trials. Omit offsets (M − W) mod 4 of 3, 1 and 2 on world, A and B respectively, including during route selection. Other cues can occur with a held-out W,M pair. Cue-symbol combinations in the test set are new. The actors and task instructions are familiar. Test all 4,096 paired scenes under each of three late cues at baseline and under four paired changes, giving 61,440 responses per policy per seed. A memory edit changes V by one. A world edit changes W by one. A rekey edit changes U and V in opposite directions and keeps M. A nuisance edit changes one random distractor. All arithmetic is mod four.

## How the route is learned

Given the admitted channels, propose three candidate sources. W is the visible world alone, P is only the admitted channel values, J is their union. P need not be the correct pair. If nothing was admitted all routes fall back to W and risks are marked −1. Estimate each source's average payoff for each cue, code and attempted button on split 10, using zero for unobserved cells. Select the lowest mean squared prediction error on split 13 separately by cue. Exact ties prefer W, then P, then J in increasing order of source dimension. We prospectively score WPP as correct, meaning W for the world and P for both readers. No labels about which question needs which source enter the underlying choice. The validation split is reused for selection and routing. The independent crossed test panel is the sole basis for conclusions about performance.

Before seeing the cue, encode W, P and J in three parallel 16-dimensional states with shared weights and masked inputs. The cue selects one of those states for the second recurrent step. All arms use this bank at test. During fitting, compute only the state chosen in each row. It is algebraically identical since the source bank has no competition and the unused branches have zero gradient. Assert identical greedy actions from the two implementations on every training row after each fit. Parallel transient storage and the supplied option to withhold a source are additional design assumptions.

All three neural arms start at the identical base checkpoint with identical minibatches, reset Adam, width 16, batch 192, and 1,400 further steps (1,120 at .012, 280 at .003). The bank has no new neural parameters. Routing adds a discrete selector and training-time table fitting. The joint and sham arms share the selection computations. All use the same discovered candidate channels. The table baseline can select from the whole input pool and is deliberately competitive.

| Policy | During learning | During evaluation |
|---|---|---|
| joint | J for all | J for all, replicating E-B's discovered model |
| routed | Selected by cue | Same |
| sham | Selected routes rotated one cue left | Same rotation |
| joint_cut | Reuse joint weights | Apply learned routes |
| routed_mix | Reuse routed weights | J for all |
| table | Fit E-B cue-specific scalar reward table on split 10, source chosen on 13 | Greedy table |
| copy_A | No training, access to actual A | W for world and A for both readers |

Rotation preserves how frequently each source is used. It may leave one reader unaffected. The two test-only interventions change the inputs to frozen parameters. They also change the distribution of hidden states. An effect establishes dependence under this intervention, without uniquely identifying the computational mechanism.

## Decision rules

Use 14 two-sided Clopper–Pearson intervals with Bonferroni tail .05/28. A within-seed criterion passes at the population level if the lower limit exceeds .70 and fails if the upper limit is below .70. Otherwise mark it inconclusive. Each seed contributes once per criterion. The family adjustment covers this stage only. Iterations of research across stages are exploratory. Criteria 2–4 and 8–10 preserve E-B absolute targets. The new effect floors require material recovery of the earlier lost accuracy and leakage. They are design choices.

| ID | Per-seed criterion |
|---:|---|
| 1 | Correct pair and WPP selected |
| 2–4 | Routed reader ≥90%, held-out ≥80%, world ≥95%, separately |
| 5–6 | Held-out gain ≥30 points over joint and sham, separately |
| 7 | Reader leakage on a world edit at least 20 points below joint |
| 8 | Memory tracking ≥85%, world leakage ≤5% |
| 9 | World tracking ≥95%, reader leakage ≤5% |
| 10 | Rekey and nuisance changes each ≤5% |
| 11 | Held-out gain ≥10 points over joint_cut |
| 12 | Held-out gain ≥10 points over routed_mix |
| 13 | Held-out accuracy no more than 2 points below the fitted table |
| 14 | Held-out advantage ≥5 points over the fitted table |

Require all 1–10 for a neural transfer rescue within this circuit. Assess 11 and 12 separately for the value of training with the selected routes and keeping them active. Criterion 13 is a descriptive tolerance test across seeds. Criterion 14 challenges a stronger advantage claim, impossible if the table is perfect. Even a rescue and a table tie leave the Level 8 claim unresolved. Follow the [publication and replay workflow](../WORKFLOW.md) before any further study.
