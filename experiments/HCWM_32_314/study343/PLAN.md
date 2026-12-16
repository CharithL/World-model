# HCWM 3.43 | Can a learner use more than one bit of evidence when the question comes later?

Prospective continuation of [3.42](../study342/README.md) on hcwm-23 at [9456387](https://github.com/CharithL/World-model/commit/94563873de392f2532082d96c7584e571773beca). The earlier one-bit comparison failed. Preserve it. Publish, verify and run the mathematical stage before fitting. The [workflow](../WORKFLOW.md) applies to both stages.

## Task and controls

Keep the two equally likely locations, independent noise on each bit, .38 faulty and .02 healthy, .025 for eight reference bits, free skip and a single terminal goal. The fault persists from the test through that goal. Use the withheld both-reused combination from 3.42 and its three-bit parity objective. This time the agent knows both channels will be used. Only one stage can be protected, and protection is optional.

1. Before the goal offer, choose skip, the ordinary port through both stages, or a selective port. There is one purchase at most. The reference produces a mismatch count from 0 to 8. The selective port goes through memory alone. Also run an exactly paired external mirror through the relay alone, exchanging the two stage identities throughout. These are paired controls, never extra independent fits.
2. Commit a message. Erase the raw record. No actions, side channels or other evidence cross this boundary. The port identity and any exogenous shared randomization are permitted. Neither can encode a result that has not yet arrived.
3. Reveal an independent uniform offer from memory or relay crossed with a price of .09 or .29 token. Pay to replace that stage by a fresh .02 channel, or leave both alone. The first goal terminates the episode. Net reward is success minus fees. One point is .01 token. For an early-information control, reveal the same offer after purchase but before encoding.

The prior, fees, question distribution and learned architecture are supplied. A matched alias sends both paid tests through both channels. There, any acquisition is uninformative about the faulty stage. No successful result can identify a self-specific concept using these matched laws alone.

## Exact stage

The two noise rates after action determine parity success as (1 + [(1−2m)(1−2e)]³)/2. Use rational arithmetic for packet probabilities, fees and comparison. Enumerate all 256 binary partitions per paid port up to swapping labels, including constant messages and every non-monotone encoding. For each partition optimize leave versus replace separately for each message and each later offer. Maximize net over ports and skip. This is the true-law optimum over two possible messages even if the learner uses the entire packet. Under independent bit errors conditional on the count, the remaining packet details carry no location evidence. Fixing all random tapes reduces any randomized strategy to a mixture of deterministic ones, whose mean cannot exceed the best member. This bound concerns two possible messages, not a mutual-information budget.

With all counts retained, optimize separately for each count and offer. Tabulate the four-action signature per count. If all optimal choices are strict, distinct signatures require distinct messages for zero loss. Check whether three messages suffice and whether an early one-bit action code recovers full value. Report all partitions, both stage directions, paid ordinary, selective, skip and the alias optimum.

**Stop before fitting** unless the full selective net exceeds skip by more than .005 token, the best one-bit selective policy beats skip, the full advantage over the best one-bit policy exceeds .0025, both mirrors agree exactly, three signatures suffice and are necessary, early one bit is lossless and the ordinary port loses its fee. No fee tuning after this check. Lock half the exact gap as the practical margin for the learner over the optimal late one-bit ceiling. Publish and verify this stage's outputs and replay before moving on.

## Conditional learning stage

If feasible, prepublish the detailed learning protocol and executable implementation as a separate revision before fitting. Use 40 new independent calibration tables, each with 131,072 randomized single-bit trials, starts 3430000–3430039. Preserve the original 3.42 one-dimensional outcome learner, held-out route, supplied additive extrapolation and raw copy-success predictions. No location labels or transfer feedback. Compare to the true-law one-bit ceiling above, a simple three-message alternative and direct records. Retain external symmetry, alias and interventions within a fixed fault choice. Distinguish evidence for using more than two states from evidence for a continuous code.

## Restart

From experiments/HCWM_32_314 with Python 3.12.16 check the remote revision, then `sha256sum -c study343/bound.sha256` and `python -m study343.bound study343/bounds` into a fresh directory. Publish every result before replay. For replay replace the destination with study343/check_bounds and compare the two folders including manifests. A stopped gate ends this study. A passing gate permits the conditional protocol. See [continuation notes](../CONTINUE.md).
