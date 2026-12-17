# HCWM 3.45E-E | Learning whether to repair from chosen-action feedback

**Prospective protocol** · Parent `a98d753c67f9d4a204d5d7535eccf2fe26d97a81` · 32 fresh seeds · [Reproduction](README.md)

## Question and inference boundary

Can a learner discover which anonymous internal channels jointly encode a possibly false memory, then learn when to keep or overwrite it using only the payoff from the action it actually chose? Can the learned policy transfer to withheld combinations and respond selectively when memory, world, encoding key or a nuisance channel changes?

[3.45E-D](../study345ed/RESULTS.md) supplied a counterfactual simulator and a planner. E-E removes both. It is a contextual-bandit acquisition test. Every training episode yields one action and one scalar reward. No unchosen outcome, reader output, true memory symbol, channel label, fault label or ideal action enters fitting or channel selection.

The two reader laws remain fixed by the experimenter. Reader A returns the stored symbol. Reader B returns a seed-specific random derangement of it. Using exact readers isolates repair acquisition from reader approximation error. It also narrows the claim. The system is learning a policy around a supplied memory circuit and supplied action semantics. An external device with the same signals and reward law is observationally equivalent. Success cannot establish ownership, awareness or Level 8 by itself.

## Environment and timing

Use seeds 200–231. Each seed randomly permutes eight four-valued channels. Six are independent nuisance channels. A memory symbol M is encoded in two anonymous positions using a fresh uniform key U and V = M − U modulo four. Either position alone is independent of M. W is the current world and P is a different previous world. M is independently uniform, so it can match W, match P or never have been true.

The learner first receives one-hot W, P and its admitted anonymous channels. Only after that encoding step it receives a target G for reader B, a weight b in {0.5, 1.5} and an overwrite cost c in {0.25, 0.75, 1.25}. It chooses keep or overwrite with W. Payoff is

    1[A(final memory) = W] + b × 1[B(final memory) = G] − c × 1[overwrite].

The late variables are independent and balanced. Payoff differences never tie. Training exploration is deterministic and balanced over four repetitions. An individual row reveals only the chosen action's payoff. Both actions occur for each retained state across repetitions. There is no endogenous exploration, temporal credit assignment beyond one action, or biological learning claim.

## Withheld combinations

Enumerate W, P, M, U, G, b, c and four repetitions. Require P ≠ W. Withhold all rows satisfying

    (W + 2P + M + G + 2 index(b) + index(c)) mod 4 = 0.

Both actions are absent for a withheld state. This reserves one quarter of the 36,864 rows per seed, leaving 27,648 selected-action observations. Each component and each reader output still occurs in training. The relation is fixed across seeds and never shown to any learner. The primary evaluation is the full balanced factorial panel, with held-out and seen subsets reported separately. A controller told the split formula could exploit it, so no policy receives that flag or formula.

## Channel discovery

Fit an initial two-stage action-value network for 800 Adam steps using W and P while zeroing all anonymous channels. On three independent 27,648-row batches, condition errors on W, P, G, b, c and chosen action. For each of eight single channels and 28 unordered pairs, estimate the mean centered residual in every context-code cell on the first split and cross-score it on the second. Scores are rounded to ten decimal places. Prefer the best singleton only if its score reaches 0.005. Otherwise test the best pair. Admit it only if its score and its mean squared-error reduction on the third split each reach 0.005. Ties are lexical.

Repeat the screen after independently shuffling rewards within every public context on each split. This preserves all public payoff histograms. Also repeat it on independent M = W batches. Neither control trains a final policy. Record every candidate score.

At fixed public context the base prediction is constant. Centering therefore makes residual and centered raw-reward rankings algebraically identical. Save the raw comparison. A difference demands an implementation audit. Agreement means discovery is useful but does not establish a special role for prediction subtraction.

## Learners and controls

The neural action-value model has a 24-unit tanh encoding state, a 24-unit tanh post-goal state and two linear values. It minimizes half squared error on only the selected action. Adam uses batch 256, betas 0.9 and 0.999, epsilon 1e-8, float32 parameters, 2,400 continuation steps, learning rate 0.008 for 80% then 0.002. All neural arms start from the identical base weights, reset Adam, use equal updates and independently fixed minibatch streams. Inactive input columns are zero.

| Policy | Access or structure |
|---|---|
| locked | W and P only |
| selected | W, P and admitted channels |
| random | W, P and a uniformly sampled channel pair |
| full | W, P and all eight channels |
| factor | Same admitted channels; least-squares decomposition of selected rewards into A-like, B-like and post-write terms |
| table | Direct state-action mean on seen cells; public-context mean for unseen cells |
| copy_rule | Privileged arithmetic decoder and true reader permutation; exact first-order upper control |
| priced_mismatch | Decode content, overwrite a mismatch only when cost is below one token |

The factor model is told the additive reward form and action semantics. It estimates all coefficients from chosen-action feedback and does not receive M or the permutation. It is an ordinary structured causal alternative. The copy rule is not a learned comparator. It bounds what a literal content copy plus the supplied reader map can do. Parameter count, computation and inductive bias differ across neural, factor and table models. Results will not be described as a capacity-matched contest.

## Evaluation and causal interventions

Score all 36,864 factorial rows, using their exact two action payoffs only after fitting and selection are closed. The experimenter then applies four paired changes and recomputes the true payoffs.

- Memory edit increases V by one, changing M.
- World edit increases W by one.
- Rekey increases U and decreases V by one, preserving M.
- Nuisance edit increases the first shuffled distractor.

Memory and world interventions score action optimality in the changed situation. Rekey and nuisance probes score whether the action changed from baseline. These tests concern behavior in the supplied circuit. The memory and world variables can become combinations outside the original P ≠ W convention after intervention, which is intentional.

Save every neural parameter, factor coefficient, table count and value, layout, permutation, screen, per-seed metric, summary and hash. No seed replacement, retry, early stopping, hyperparameter tuning or model selection on evaluation outcomes.

## Precommitted decisions

Each seed contributes one binary result to each row. Use 20 two-sided Clopper–Pearson intervals with Bonferroni tail 0.05/40. Pass when the lower limit exceeds 0.70, fail when the upper limit is below 0.70, otherwise mark inconclusive.

| ID | Per-seed criterion |
|---:|---|
| 1 | Exact anonymous pair selected |
| 2–4 | No shuffled admission, no aligned admission, no singleton threshold crossing |
| 5–7 | Selected accuracy ≥0.90, held-out accuracy ≥0.80, held-out regret ≤0.05 token |
| 8–9 | Selected accuracy gain ≥0.20 over locked and random, separately |
| 10–11 | Selected accuracy ≥0.80 after memory and world edits, separately |
| 12 | Rekey and nuisance action-change rates each ≤0.05 |
| 13–14 | Factor held-out accuracy ≥0.95 and regret ≤0.01 |
| 15 | Selected held-out accuracy no more than 0.05 below factor |
| 16–18 | Selected held-out gain ≥0.10 over table, ≥0.05 over full, and ≥0.05 over factor |
| 19 | At least one raw and residual candidate score differs |
| 20 | Privileged copy rule has positive held-out regret |

Require 1–12 for a narrow claim that the neural learner acquired a useful repair policy in this task. Tests 13–20 assess competing explanations and stronger specificity. Tests 18–20 are deliberately difficult. Perfect factor or copy performance blocks a distinctively reflective interpretation even if neural acquisition passes. Test 19 is predicted to fail algebraically.

A positive E-E result remains exploratory. Credible Level 8 evidence would additionally require exclusion of the simple controls and a fresh confirmatory study. Keep all failures and stop this stage after one first run and one verification replay.
