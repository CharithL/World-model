# HCWM 3.45E-A | Can a first-order controller pass a false-memory test?

**Prospective mathematical preflight · 16 December 2026 · hcwm-23**  
Predecessor [3.45D](../study345d/RUN_LOG.md) at a863f987e0ddfa5f5594f95324a649bfc1c563c3. This document defines the experiment before execution. No training, fitted thresholds, pilot data or selected seeds. Run only after publishing and verifying this plan, executable files and input hashes. Keep all failures.

## Question and limits

Level 8 here means representing the content of an internal representation as potentially different from the world. The proposed observation is that an agent can act on reality, predict a reader of its memory even when that memory was never true, and choose an appropriate repair. Could an ordinary copy, conditional action values or limited temporary storage reproduce this pattern? Can those alternatives also pass the proposed interventions?

Three questions must remain separate.

1. **Access.** Does knowing the content of memory improve decisions over the best use of world history?
2. **Retention.** How many distinct messages must survive to answer a late question about either the world or memory?
3. **Interpretation.** Does any success uniquely require the agent to model a representation as a representation?

The first two are finite decision problems. A positive value of information establishes an incentive. It cannot identify the mechanism that earns it. This is a test of the measuring instrument, not an estimate of an organism's intelligence.

Design motivation comes from the researcher's Level 8 methods note, pp. 4–7 and 12–13, and the accompanying metacognition monograph, pp. 8, 26–27 and 92–94. We use the suggested never-true write, paid look, separate causal routes and intervention checks. The alphabet, exact prior, fees, responses, delayed channel and stopping rule below are new design choices. They are not estimates of biological parameters. The earlier [matched-state comparison](../README.md#what-changed-the-conclusion-in-315) and [3.44](../study344/README.md) motivate equal-information controls.

## Panel A · Acquisition, prediction and repair

Every permutation of four distinct symbols (P,O,X,Y) in {0,1,2,3} has equal probability. P is an earlier world value and O the last observed value before a possible change. The external record is a protected snapshot of O that does not update again. X and Y have never occurred in that history. The full observer can read P, O and the current memory M. An explicit visual cue reveals the new world only in V. A flag indicates a scheduled physical resample only in F. No other mode label is supplied. W is the current world. The post-resample world target is Z, an independent uniform symbol. We enumerate Z even when unused, giving every mode 96 equally weighted elementary rows, with exact multiplicities. They are probability weights, not independent experimental subjects.

| Mode | Event | W | M | Free signal beyond history and M | World target |
|---|---|---|---|---|---|
| S | Stable | O | O | None | O |
| V | Visible change and automatic update | X | X | X | X |
| H | Hidden change, memory stale | X | O | None | X |
| P | Memory rewritten to the earlier value | O | P | None | O |
| N | Memory rewritten to a never-true value | O | X | None | O |
| B | Hidden change plus a different never-true write | X | Y | None | X |
| F | Physical resample after the look opportunity | O | O | Resample pending | Z |

**Core** gives equal prior probability to S,V,H,P,N. **Joint** adds B and gives each of the six modes equal probability. **Resample** contains only F. Observers know the panel and prior. B is a stress test for the ambiguity of N and B before a look. F isolates the value of information about a future random outcome. The main comparisons are within a panel. Conditional results on a single mode always retain the policy optimized on its full panel.

### Timing and reward

1. Read available signals. Choose once between a paid, exact, non-destructive look at W and skipping. No subsequent conditional purchase. A look leaves M unchanged. It never reveals Z.
2. Commit simultaneously to a world guess, a prediction of a deterministic reader that outputs M, and a maintenance operation. A reader accesses the pre-repair memory. Operations give no additional feedback before the guesses. No cause judgment earns a reward.
3. Earn one token for each correct guess and one for leaving memory aligned with W. The maintenance score refers to current W even in F. Pay the operation cost and any look fee. Keep costs 0. Restore copies O for 1/20 token. Capture writes W for 1/5 token. Capture is blind, so an agent can pay to update without gaining a free answer. In F the resample occurs after these commitments and controls only the world-guess payoff. No repeated benefit or feedback across trials.

All computations use 200 integer ticks per token and exact rational division. Fees in ticks are 0, 20, 110, 115, 118, 120 and 140. The principal comparison costs 1/10 token. The other fees include ties and a price between two analytically predicted decision boundaries. For every full-observer information set save the break-even fee, optimal skip action, possible post-look responses and choice. The breakpoints determine behavior even between fee grid points.

### Information and policy controls

Each table is optimized separately at the same price and prior. The physical and visible cues are shared. Restoration is an opaque command when the protected record is hidden.

| Name | Information or algorithm |
|---|---|
| full | P,O,M plus shared cues, W only on purchase or when already signaled |
| history | P,O and shared cues without access to M, with the same look option |
| match | History plus M=O, and after purchase M=W, without M's identity |
| no_record | M and shared cues, with both prior values hidden |
| world | Shared cues and the look option alone |
| informed | Full plus W for free, still no Z |
| flat | Same information as full. Maximize each of 48 scalar action payoffs by context without representing fault identity |
| wire | Compare and copy rule below |
| always | Buy, use the visible W for the world, copy M for the reader, perform the cheapest repair that aligns memory |
| echo | Skip, answer both from M, keep |

For a bucket of indistinguishable rows I, define U(I) as the maximum sum of terminal payoffs over all common action triples. One solver factors U into the modal world guess, modal memory guess and best maintenance score. The other checks all 4 × 4 × 3 actions using total reward alone. For a look splitting I into buckets I_j the value in ticks per occurrence is

    [sum_j U(I_j) − U(I)] / |I|.

Buy strictly below that value. Ties skip. Terminal ties choose the lowest symbol and then keep, restore, capture in that priority order. No policy can use a post-look observation in the buy decision. Check that both solvers agree on every bucket, all realized payoffs match the dynamic program and all reduced controls stay below or at the appropriate ceilings.

The flat table is a limiting construction with exact expected rewards for all actions, not a finite-training result. On any finite two-stage task with perfect recall a first-order table indexed by available observation history can store the optimal action. This is an existence argument even when a large table is implausible. The separate wire rule tests whether a compact shortcut also suffices.

### Falsification by an explicit rule

Always pass M straight to the reader prediction. For F guess 0 and keep. For V use the cue and keep. In the other cases:

- M=O implies the S/H mixture. Without looking, guess O and capture. The world success probability is 1/2. A look can improve that to 1 and raise expected maintenance from 4/5 to 9/10. Predicted break-even price is 3/5.
- In the joint panel, M distinct from P and O implies the N/B mixture. Without looking, guess O and capture. Looking can raise expected world success from 1/2 to 1 and expected maintenance from 4/5 to the mean of 19/20 and 4/5. Predicted break-even price is 23/40.
- Otherwise guess O and restore. After a purchase use W, keep if W=M, restore if W=O and otherwise capture.

The wire is a deliberately strong, designer-written alternative. It can exploit the task's public rules. Exact net reward, and separately per-mode performance, determine whether this defeats the proposed inference. It has no latent variable for awareness, fault type or the accuracy of its own model.

## Panel B · Information, confounding and feedback

Compute exact conditional identification and answer ceilings with and without a forced look. The evaluator may use mode labels. The analyst explicitly conditions the prior on each named subset in this panel, making these optimistic diagnostic ceilings. Do not average them to score Panel A. Include N alone, B alone, H/N, S/H, N/B and both pooled panels.

- In N, P and O exclude two colors. Even a perfect world history leaves two equiprobable possibilities. Test a one-bit code indicating the lower of the two remaining symbols. A threshold on equality with reality cannot reveal which false content is present. In B, seeing the third distinct world value can leave only one candidate by exclusion. Report that leak explicitly.
- Pair H and N equally with a free view of (W,M). Their ordered unequal pairs have identical distributions. Calculate optimal cause classification and total action reward when O is hidden and when O is readable. In both conditions the restore command can copy O. This isolates the gain from identifying which repair will work.
- In a separate learning-support test, train conceptually on all aligned W=M pairs. Compare two candidate reader functions, one following W and the other M. Compare their complete action-payoff vectors for every output permutation. Then evaluate every conflicting pair. This tests observational equivalence on training support. It does not simulate an optimizer.

## Panel C · Delayed question and finite memory

Draw W,M independently and uniformly, giving all 16 ordered pairs. Observe both once, retain at most b distinct messages and remove the original inputs. Reveal a fair query asking for W or M and an independent random permutation of the four response buttons. The agent must output the permuted answer. The retained message is the only channel from encoding to response. There is no external record, timing channel, policy-state bypass or feedback. This is a separate balanced diagnostic with no maintenance action.

Each message decodes to a pair of canonical answers because the permutation can be undone. Randomization cannot improve the maximum. With a fixed decoder each input has a best deterministic message, and with a fixed encoder a best deterministic decoder exists. Duplicates need not be used. Exhaust all 65,535 nonempty subsets of 16 canonical pairs. For each b from 1 through 16, store the best hit count out of 32 equally likely input-query pairs, the number of tied codebooks and one witness. Replay that witness under all 24 permutations. The analytic numerator is

    16 + b − max(4−b,0)^2.

Every selected pair gives one extra hit beyond the first. Every cell in a selected row or column gets at least one hit. At most min(b,4) rows and columns can be covered, achievable together by diagonal pairs then any remaining pairs. Independently score world-only, memory-only, agreement, each single value with agreement, unordered contents and two raw copies. This is a capacity bound on information under the stated channel, not a lower bound on the number of neural units.

## Panel D · Causal false positive

Keep W,M fixed and use a literal buffer Q=W, R=M plus an unused duplicate Z_buffer=M. Apply a late permutation to both readouts. On every pair and permutation, set Q or R to each of the three other colors, erase one to a fixed symbol 0, or change only the disconnected duplicate. Confirm the corresponding readout follows a write while the other is unchanged. Test whether erasure removes the relevant answer down to 1/4 with the other intact. A disconnected but perfectly decodable duplicate checks the difference between decodability and use. This null realizes a functional content copy. It says nothing about whether such a copy was learned, understood as fallible or is itself sufficient under a weaker definition of representation.

## Decision table

These are exact logical criteria. No sampling errors, significance tests, neural training or pooled percentage of progress. Some entries deliberately challenge a claim already vulnerable to an analytic counterexample. A failed specificity criterion is an informative outcome. Output each decision individually.

| ID | Required condition |
|---|---|
| 1 | On N after looking, history predicts the reader less accurately than perfect content access |
| 2 | At fee 1/10, full earns strictly more than history on core |
| 3 | Revealing O improves both H/N cause identification and reward with W,M visible |
| 4–5 | S/H and N/B each move from 1/2 to 1 mode identification after a look under full access |
| 6 | At fee 1/10, full buys sometimes on core, never on F and gets 1/4 world accuracy on F |
| 7 | Sixteen messages allow perfect late answers and four do not |
| 8 | Both candidate readers have identical rewards on aligned trials and the W shortcut fails on every conflict |
| 9 | Full outperforms the hand rule in at least one panel and fee |
| 10 | Full outperforms flat action values somewhere on the same grid |
| 11 | One content bit is insufficient for a perfect N reader with public history |
| 12 | Two literal copies are insufficient for perfect late-query accuracy |
| 13 | The copy system fails to reproduce at least one of perfect intact scores, selective write following, selective erasures or the inert-duplicate control |

Require 1–8 jointly for the information and support checks. Require 9–13 jointly to exclude these alternatives. If the first group fails, record STOP_NO_SIGNAL. Otherwise any failure in the second group means STOP_LEVEL8_CLAIM. Even if all criteria pass, REVIEW_ONLY permits design review only. In particular, the flat-table argument predicts that black-box behavior alone cannot certify a mechanism. Do not launch 3.45E-B automatically. A future learning study would need a different claim about acquisition, constraints and internal causal organization. No result here implies impossibility of Level 8.
