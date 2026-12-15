# HCWM 3.28 | Can a recurrent selector retain evidence as it arrives?

3.26 gave the selector summaries of stored scores. 3.27 found only modest gains from changing survival costs. Remove the selector's history buffer and its explicit match features. Test a learned 16-unit recurrent state. This is a controlled change to the selection mechanism. The frozen 3.26 action-value estimator still uses histories of similarity and outcomes. The experiment cannot show that a complete agent learns from raw observations without assistance.

## Information boundary

Each observation contains a signed command and movement, the realized answer and check, and both controllers' three pre-action scores passed through tanh. Include every distinct pairwise product of these ten entries. At each of sixteen observations a tanh recurrent layer updates a state. The final readout combines the state with the current command and movement and their product. It receives no past array, option outcome, route or task label at decision time. The two-channel structure and score telemetry remain supplied. During training the historical array is available to the gradient calculation. The deployed selector carries only its recurrent state.

As in 3.26, predicted payoff is the midpoint of the two candidate channel values plus their half difference times a signed mixing weight. Train from one random option's realized scalar payoff and random stakes, with gradients only through this scalar error. The archived base payoff regression stays frozen. Use four seeds on the same four training pairs and test on the other eight, 8,192 fresh episodes each. Keep task, command, fault, polarity and intervention splits. Use 20 Adam epochs of 256-example batches, learning rate .003 decreasing to .00045. Keep the final epoch without test-based choices.

## Controls

- Fit a separate copy of the same architecture directly to the hidden identity during training only. It is a diagnostic of learnability with supervision. Do not copy any parameters or gradients to the reward learner.
- In frozen evaluation reset the recurrent state before the last observation. Separately hide the latest four steps' strengths and realized outputs while continuing to provide commands and movements, with or without prior state. Also zero all strengths, swap the recorded bodies, and compare the fixed eight-step counter.
- Construct a matched history with opposite active and polarity paths at every step, keeping movement, commands and both bodies' scores fixed. Only prior realized answers and checks can differ. Transplant the resulting recurrent state into the original decision immediately before its query. Also transplant after twelve steps followed by the final four original updates. Keep the original base values and correct scoring labels for these causal tests. Repeat the final transplant using a randomly permuted donor. If both histories give identical past inputs their final states must match exactly.
- Evaluate a privileged Bayesian filter given the true transition laws and the deterministic action rule. At each observation the command and movement fix the XOR of route and polarity. Update the probability of the two compatible routes with the .25 and .04 switch hazards, then exclude any route whose past predicted action disagrees with the realized output. The final query has no realized output. This diagnostic uses design knowledge and is neither a learner nor a Level 9 result.

## Decisions

Primary identity criteria require nominal paired 95% t lower bounds above .70 for reward-only controller accuracy, .03 for improvement over the one-step reset, .02 for improvement after the four-step gap over a reset at that gap, .10 for the decrease after final matched-state transplantation, and .05 for the extra decrease relative to the random donor. Require all five. Report the four-step transplant, score ablations, supervised, fixed and Bayesian controls separately. A stronger comparison requires a positive lower bound over the fixed counter.

For each of majority and parity, for answers and checks separately, score the 3.25 opposite-order subset under both sign incentives. Require a lower bound above .55 and a positive gain over the last-step reset on all four outcomes to claim general transfer. Also report all discordant cases. First average the four fit seeds within body pair, then use eight pair means. All intervals are nominal. Do not promote a supervised score to an autonomous result. This is a memory-use assay. It cannot establish ownership or independent self-modelling.

Use 'JOBS=4 bash study328/run.sh study328/results' from experiments/HCWM_32_314 after publication. Repeat with JOBS=3 into study328/replay. Preserve all fitted models and seed measurements.
