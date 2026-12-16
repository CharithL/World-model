# HCWM 3.44 | When can repeat computation localize a fault?

Prospective study following [3.43](../study343/README.md) at [e0fbcb7](https://github.com/CharithL/World-model/commit/e0fbcb78cbeef1994552a405463fcf510076c25a). Keep acquisition fixed. Treat localization, memory capacity and identification of self as separate questions. Follow the [workflow](../WORKFLOW.md). Publish and verify this stage and replay its results before fitting.

## Physical distinction and information boundary

An agent learns to combine three signed cues to infer a binary answer. The correct answer is the majority of the three clean, polarity-corrected votes. The two anchor votes are reliable. The last vote can fail twice. An external source can invert the third cue before it is cached. During inference the agent can add the third learned contribution with the wrong sign while accumulating the decision score. This error is inside the vote computation before thresholding. A nonpivotal contribution cannot change the answer. Monitor and classifier are distinct. The monitor responsible for protection observes answer disagreements, with no access to raw cues, weights, targets, corruption flags or hidden fault labels during diagnosis.

One persistent fault is internal or external with equal probability. The faulty stage errs with probability .30 per fresh use, the healthy one with .10. The single-pass probability of a corrupted third vote is .34 under either location. For any fixed clean triple a swap of the two realized flips leaves the sum and prediction identical. This is exact observational matching at the monitor's interface before intervention. It would not hold for an observer with access to every internal variable. Terminal rewards after a selective intervention need not match.

Eight independent challenges use opposing anchor votes and a uniformly random third vote. Each challenge requests two computations. Retain only their disagreement count. Every main method receives the identical packet at a fixed cost of .002 token. There are no extra probes, purchases or side channels. The four test conditions are as follows.

| Condition | New randomness on the second call | What can be identified |
|---|---|---|
| Cached | Inference sign only, preserving the received cue | Accumulator instability versus an upstream fault |
| Fresh | Both stages resampled on the same clean item | Neither location, even with full answer pairs |
| Reversed | Only upstream sign resampled, same arithmetic error draw | Same packet laws with the locations exchanged |
| Outsourced | The stochastic computation is performed by an external service after the cache | Identical transcript to cached local computation |

The last control is a constructive counterexample. Move the signed addition and its noise to a remote service, with the local client receiving the same response and having the same options to replace the downstream or upstream operation. For any coupled draws, all pair outputs and consequences coincide. No choice using these records can determine who owns the downstream operation. In the fresh control even the downstream versus upstream labels are indistinguishable. The cached condition changes the available evidence by design.

## Decision after storage

After the message is committed, reveal one of six independent uniform offers. Replace just the internal computation or just the external source with a healthy copy at .018, .040 or .062 token, or decline. Test the first answer on a new triple with independent uniform votes. Now the third vote is pivotal with probability one half. The episode ends immediately. One point equals .01 token. Record a separate cost-free binary location readout based on the predicted benefit of each repair before fees. Location does not need more than a bit. The value of extra messages concerns responding to late offers.

## Exact stage and stopping rule

If the independently resampled flip has probability p, its disagreement probability is 2p(1−p). Enumerate ordered response pairs and all nine binomial counts in exact rational arithmetic. Compute net values under each offer and fault. Exhaust all 3,281 unlabeled partitions of nine counts into at most three nonempty groups, including nonmonotone assignments. Each group can choose its own optimal binary response to each offer. Arbitrary randomization is covered by fixing the random tapes and taking mixtures. Conditional on count, packet order and the initial fair response signs have no additional location information. The bound concerns three possible stored messages with no other evidence path.

For the unrestricted policy enumerate the six-action pattern for each count. Strict optima with positive mass require different messages for different patterns. Verify that grouping by the pattern attains full reward. An early offer allows a one-bit action code. An extra no-packet reference avoids the fee. Verify that fresh testing loses exactly its fee, the reversed experiment exchanges likelihoods and the external service matches the original.

**Stop before fitting** unless cached optimal location accuracy exceeds 70%, at least four response patterns are necessary, the best three-message policy beats free skip, the full gain over skip exceeds .001 token, and the full advantage over the better of three messages and free skip exceeds .0002 token. Lock half that gap as the learning margin. Retain failed results. No tuning to the gate.

If feasible, publish a separate fit protocol before 40 independent outcome fits (streams 3440000–3440039, 1,048,576 calibration episodes each). Use randomized protection actions, no fault teaching, a scalar learned from outcome predictions, matched empirical and optimal three-message policies, direct tables, a state intervention, fresh and reversed controls and the identical service. Precommit individual criteria before running. A difference in localization cannot by itself demonstrate independent self-modelling. This experiment supplies the reference challenges, intervention access and decoder structure.

## Restart

From experiments/HCWM_32_314 on hcwm-23, check the remote revision, run `sha256sum -c study344/bound.sha256` and `python -m study344.bound study344/bounds` with Python 3.12.16. Publish every output before replay at a different destination. Compare every file and both manifests before proceeding. Keep existing results intact.
