# HCWM 2.2A | Can the passive test distinguish inference from a shortcut?

Pre-execution protocol, 15 December 2026. Parent CharithL/World-model at 9791d0d2849a31f048b1a65428df1a54faf9c8c5. This is a measurement audit. No fit, search, new genome, parameter tuning or model selection. Publish this note, code and input digests and check the GitHub revision before compiling or running. Preserve all outcomes in a second commit.

## Question and prior information

2.2's plan gives four errors to each 12-accept branch, with the retention errors placed at the longest delays. Its code requires at least four delays of 2 or 3 and at least two zeros. Thus a single bit (any error at delay 0 or 1) is always off under the synthetic retention label. This was known before this audit. We expect roughly 95 net points from this shortcut, compared with the published 67.2 from the observer. We test the size of that advantage, whether it survives plausible noise and switches, and whether a controlled contrast still detects use of the remaining evidence. The archived 2.2 scores are already known.

## Sampling

- Reproduce the original 24 streams of 512 pairs from the 2.2 source (MT19937 seeds 12000–12023). Check all four baseline rates at gaps 0 and 3 against both archived generation tables. Summarize archived evolved arms by averaging eight selected members within seed. These tables contain no genomes. Never infer how the evolved agents would act on new histories from their old averages.
- Freeze two separate fresh panels before execution, first and confirmation. Each has 24 independent seed blocks, 2,048 cases per block per condition. Seeds are 2200000 + 100000 × panel (0,1) + block (0–23) + stream offset (0 through 700 by hundreds, see audit.cpp). Confirmation uses independent draws and the same implementation. Do not tune between panels.
- Present one branch at a time. No controller sees the partner, label, future outcome or latent state, except the explicitly named play oracle. Query delay 3. Gap 0 is primary. Gap 3 adds three forced accept successes at delay zero and retains the original label. These successes provide evidence, so this is not a pure test of forgetting.

| Condition | Data and purpose |
|---|---|
| original | Unmodified 2.2 history sampler. Its shuffle both selects input errors and breaks ties in retention sorting. |
| retied | Break retention ties using a separate shuffle. Is the shared randomness necessary? |
| conditional | Keep original schedules and uniform input errors. Replace sorting by independent real retention draws, including XOR background noise, rejecting error vectors until exactly four errors occur on that schedule. The input law conditional on four is uniform. This isolates error placement, retaining artificial schedule and count restrictions. |
| matched | Draw gated schedules, then retention outcomes conditioned on four. Require both delays 2 and 3 in the first 11 events, including at least one error and one success among those high delays. Form the partner by uniformly permuting those high delays alone. Under a delay-independent fault these assignments are equiprobable conditional on the fixed information. Keep identical pairs. Match the entire error sequence, all short events, delay counts, last observation and all forced actions. Only the association of higher delays with events can differ. This is a conditional sensitivity test, with margins sampled under retention. It does not estimate population accuracy. |
| shuffle | Independently shuffle the two conditional error vectors within their common schedule, removing association. |
| symmetric | Score each conditional pair and its reversal. Exact scoring null, twice the rows, no extra information. |
| stationary | Ungated uniform delays, 12 forced accepts under a fixed fault per branch, genuine noise, no count constraint. |
| switching | First 12 accepts from the original switching scene. Label by state at step 13 and set the independent query delay to 3. No added gap. Include healthy in a separate remedy-rate measure. Forced probes ignore depletion. |

## Decisions and controls

The 2.2 net is the mean of P(correct remedy) − P(opposite remedy) over the two fault labels with equal weight. Acceptance contributes zero. Report the action breakdown. This score is not classification accuracy. Multiply fractional nets by 100 for net points. Compute each statistic per seed block, then 20,000 fixed percentile bootstrap draws over 24 blocks (paired for differences), 95% intervals, separately by panel. They describe Monte Carlo uncertainty under these generators. No adjusted significance or broad claim over agents.

- zero, one, short choose input on any error at 0, at 1, or at either, respectively. Otherwise choose retention. last uses just the most recent event and the short test. count chooses input from four errors up. sorted chooses retention iff every error delay is at least every success delay. slope chooses retention for positive empirical covariance of delay and error.
- lr uses the static, unconditioned log likelihood ratio for the two faults including the background flip. map2 uses the original three-state filtered belief and always selects the more probable of the two faults. Both break ties toward input. ideal uses that same filter with 2.2's immediate payoff, allowing acceptance. It is not the optimal classifier for synthetic labels. Include the original blind filter, cycle and stay/switch.
- Independently sum all gated delay histograms with multinomial weights and all four-error allocations. Use uniform placement for input, top allocation or conditional Bernoulli weights for retention. Report the optimal balanced single-history net (total variation), plus named rule scores. Check stationary shortcut predictions analytically. No pair information enters these bounds.
- For actual play use independent shared 96-step scenes with the original energy, switching and depletion. No forced actions. Test normal and ×0.75 faults. Record lifespan, error rate, healthy remedy use, correct remedy when needed, and frequency of 12-accept histories before live delay-3 choices. For support count the original schedule gate and four errors, then separately count top-sorted allocations. A compatible history does not imply a known causal state. Stop at depletion, unlike 2.2's full replay for secondary behavior rates.
- Compare the oracle, ideal, blind, always accept, cycle and stay/switch to three simple adaptations. Accept if no accept error occurred in the last 12 steps. Otherwise resample if any such error occurred at or below cutoff 0, 1 or 3, else rehearse. Cutoff 3 removes the delay distinction. These are explicit deployment choices, not unique consequences of forced decisions.

## Interpretation fixed before running

1. Implementation checks must pass. Reproduce the archived four policy rows per seed and gap to printed precision, match independent enumeration within 1.5 net points per fresh panel, require exactly zero for every symmetric null and for matched short, last, count and delay-blind controls. Every shuffled gap-0 interval must lie inside ±3 points. Investigate failed checks without changing the published plan.
2. Flag the original score as insufficient evidence of general inference if in **both** panels the lower bounds for original short minus ideal exceed zero and for original minus conditional short exceed 20 points. The latter is a practical contrast chosen for this audit. The original generator can still be a useful stress test.
3. Retain the matched contrast as a sensitivity check only if both lower bounds for its static likelihood rule exceed zero and the controls above pass. Require positive lower bounds for switching map2 minus short in both panels for evidence that integration beats this shortcut under switches. Other comparisons, including survival, are descriptive. No score alone demonstrates mechanism, self-modelling or emergence.
4. A corrected battery should report natural transfer and closed-loop utility alongside the matched and null tests. Do not launch training as part of this study.

## Reproduction

From experiments/HCWM_22A in a checkout with the sibling HCWM_22 folder, use Linux, g++ with C++17 and libstdc++, Python 3, NumPy and pandas. Run `bash run.sh replay` with a fresh output directory, then `(cd replay && sha256sum -c ../results/outputs.sha256)` once results are published. The build strips 2.2's entire main function before compilation. The original source and results remain untouched.
