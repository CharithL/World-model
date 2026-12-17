# HCWM 3.45E-B | Learning which internal signals a reader uses

**Prospective protocol** · Parent `aea6b00af687e52167a529fd477e73bc1aaa3416` · 32 paired seeds · [Reproduction](README.md)

## What would be learned?

When the agent's memory differs from the visible world, can prediction errors guide a monitor to the two channels that jointly determine its own readers' actions? Can it use them when a familiar question occurs with a new combination of world and memory?

[3.45E-A](../study345ea/RESULTS.md) ruled out using a double dissociation alone as evidence for Level 8. That decision stands. This separately authorized neural study tests acquisition in a deliberately bounded circuit. It drops paid looks and maintenance. It supplies a memory, two readers, the question interface, reward, a search space and an admission mechanism. No outcome establishes an independently acquired concept of representation, ownership, reflective awareness or an ability to identify internal versus external causes. A device outside the agent with the identical channels and readouts gives the same data.

The design adapts context selection and independent confirmation from [HCWM 2.3](../../HCWM_23/README.md) and [C1/C2](https://github.com/CharithL/C1_C2-Model/tree/ffe2e0f505d81e5f3baa98486bd3d7a070bd66db). C1 fits values at fixed input access. C2 looks for contextual structure in C1 errors, then admits input channels for further C1 learning. This is a categorical cross-fit implementation of that idea. It does not run the original time-series or rank tests. All data are synthetic. There are no pretrained files, imported results or external data inputs.

## Circuit and timing

Each seed permutes eight four-valued channels. Six contain independent uniform noise. The write mechanism stores symbol M using a fresh uniform key U and V = (M − U) mod 4 in two anonymous positions. Either channel alone is independent of M. The observer receives no position labels. We supply the first stage with the two true channels and train it on 128 balanced cases (4 U × 4 V × 2 readers × 4 attempted buttons) with binary success feedback. Reader A should return M. Reader B should return π(M), where π is a seed-specific uniformly sampled derangement. Both use the same trained recurrent network, frozen before the monitor is fit. All evaluations use this network's actual greedy replies, including errors.

The visible world W and memory M are four-valued. The monitor encodes W and its admitted channels into a transient state. Only then does it receive a cue for the world, reader A or reader B. It must press one of four buttons. Fitting uses balanced randomized exploration and the one binary payoff on that trial. No true answer vector, fault label, reader parameters, key, permutation, channel identity, or future reward is passed to the monitor. Reward indirectly teaches the queried answer. The trial ends after that choice. The monitor never sees multiple bits from the same trial. Feedback is from an experimenter-balanced training distribution, with no endogenous exploration or long delay.

## Samples, search and checks against leakage

Let d = (M − W) mod 4. Omit d = 3, 1, 2 for world, A, B respectively during *all* monitor fitting and screening. For each permitted cue, W and M, use all four keys, all four attempted buttons and 12 independent nuisance draws. Each of the four splits has 6,912 trials. Split 10 fits the monitor before and after admission. Splits 11 and 12 rank candidates and 13 validates the winner. The splits use independent nuisance draws, keys and buttons are balanced by construction, and the response law is deterministic. This tests new combinations of familiar variables, with no wholly new reader. Some withheld W,M pairs occur with other cues. A policy told which examples are held out could exploit their offset, so the full crossed panel is primary. There is no test flag.

For each W, cue and attempted button, center e = reward − C1 probability by its split mean. For every one of 8 channels and 28 unordered pairs, estimate the mean centered error in each context and code cell on split 11 (zero for empty). Score the mean product of this correction and centered error on split 12, rounded to ten decimals. Choose the best singleton if its score is at least .01, otherwise the best pair. Break ties lexicographically. Admit only if the score and the mean squared-error reduction on split 13 each reach .01. No retry. The reduction uses the same correction with unclipped centered errors. The absolute gain threshold is fixed in squared binary reward units, about 5% of the variance of a Bernoulli(.25) outcome.

Repeat selection with rewards shuffled separately within each W, cue and button in each split. This preserves every contextual success count while removing the relevant link in expectation. Also test aligned-only selection on independent data with M = W (2,304 trials per split). Both are admission controls using the same frozen C1. No new monitors are trained on those screens. The aligned control also changes sample size and task difficulty.

**Predicted equivalence.** At fixed W, cue and button the C1 prediction is constant. Centering cancels it exactly. We independently score the same candidates with centered raw reward and save whether all 36 rounded scores agree in each condition. A difference would first demand a numerical or implementation audit. Agreement defeats any special claim for subtracting predictions in this design. The search can still be useful.

## Learners and resources

For every seed fit the first-stage actor for 800 steps. Fit C1 on W alone for 400 steps. From identical C1 weights, reset optimizer state and continue for 1,400 steps on identical minibatches in each of four arms. All monitors have 36 input columns. Inactive columns always receive zero, with the same initial dormant weights across arms. Compute budget and parameter count match. Effective input dimensionality varies.

| Arm | Information or rule |
|---|---|
| base | Pre-admission C1 checkpoint |
| locked | W only with the same further training |
| discovered | W plus the accepted channels, if any |
| random | W plus a uniformly random pair, including chance hits |
| full | W and all eight channels, same recurrent architecture |
| table | Query-specific source and response table learned from scalar rewards |
| copy_W | Return W for everything |
| copy_A | Use W for world and actual A for both readers, privileged access |
| oracle | Use W, true slots, their sum and π, a privileged first-order rule |

The table fits mean payoffs per attempted button from split 10 for each cue using W alone, each singleton or each pair alone. Empty cells give zero. It chooses the source separately by cue with the lowest validation Brier loss on split 13. Ties prefer W, then singletons, then pairs in lexical order. It sees the same raw channels and fewer screening data, with a bias toward a single source for each task. The table and neural network have different inductive biases and costs. Neither receives M or target actions.

All neural fits use h = tanh(xX + b), z = tanh(hR + C[cue] + b), p = sigmoid(zO + d), width 16. No raw input at the cue step. Inputs are one-hot, biases start at zero and matrices are independent centered Gaussian with variance 2/(fan-in + fan-out). Minimize binary cross-entropy on the attempted button with float32 Adam, betas .9 and .999, epsilon 1e-8, batch 192 drawn with replacement. Learning rate .012 for the first 80% then .003. Greedy evaluation takes the lowest maximizing index. No early stopping, hyperparameter search, exclusions, seed replacement or tuning on results. NumPy default_rng uses [34502, seed, role], seed 0 through 31. Roles 0–6 cover layout, actor initialization and batches, C1 initialization and batches, continuation batches, random mask. Roles 10–13 generate the main splits, 20–22 shuffle, 30–32 generate alignment controls and 40 generates evaluation nuisance.

## Tests and interventions

For each seed score all 16 W,M combinations × 4 keys × 64 fresh nuisance draws × 3 queries. Score the same 4,096 scenes and questions under four paired interventions. All interventions rerun the actual frozen readers. For the memory edit increase V by one modulo 4. For the world edit increase W by one. For rekeying increase U and decrease V by one, holding content fixed. For nuisance change increase the first randomly ordered distractor by one. Keep all other inputs fixed.

Track correctness at both endpoints of a change. Memory tracking also requires the targeted reader's true answer to change. Leakage is the fraction of untouched-task predictions that change. Rekey and nuisance rates count changes across all three queries. Report all models and seeds including reader A and B, conflicts, alignment and the held-out cases. No trial is an independent replicate. A high intervention score establishes causal use within this circuit, which a lookup can also exhibit.

## Locked decisions

One binary outcome per seed for each row. Estimates refer to the fixed generator across random seeds. Use 16 two-sided Clopper–Pearson intervals with Bonferroni family coverage at least 95% (tail .05/32). A row passes when its lower limit exceeds .70 and fails when its upper limit is below .70. Otherwise it is inconclusive. The .70 reliability floor and effect sizes are engineering criteria chosen before execution. They demand repeatability on most seeds, strong absolute performance above .25 chance and substantial gains over blind inputs. They do not estimate confidence in a theory of mind.

| ID | Within-seed criterion |
|---:|---|
| 1 | Frozen readers match intended actions ≥99% |
| 2 | Exact pair selected |
| 3 | No admission under conditional shuffle |
| 4 | No admission on alignment |
| 5 | No active singleton reaches .01 |
| 6 | Discovered reader accuracy ≥90% |
| 7 | Held-out reader accuracy ≥80% |
| 8 | World accuracy ≥95% |
| 9–10 | Reader gain ≥25 percentage points over locked and random, separately |
| 11 | Memory tracking ≥85% with world leakage ≤5% |
| 12 | World tracking ≥95% with reader leakage ≤5% |
| 13 | Rekey and nuisance changes each ≤5% |
| 14–15 | Held-out gain ≥5 points over full RNN and table, separately |
| 16 | Some raw and residual candidate scores differ after rounding |

Require all 1–5 for reliable discovery, all 6–10 for usable transfer and all 11–13 for selective causal use. Report 14–16 separately. These are challenges to special explanations. A perfect table precludes superiority and 16 is expected to fail algebraically. Neither a total count nor a successful group upgrades Level 8. Preserve failures. Any change requires a new verified source checkpoint before execution. Stop after this batch and its verification.
