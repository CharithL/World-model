# HCWM 2.3 | Simulation with frozen networks

Supplement to the [published experiment](https://github.com/CharithL/World-model/commit/b61bd5c7ee027beab1e1bbd9e5076220e29d57c9). Freeze these procedures before the first run. Keep the original metrics, protocol and models intact.

## New lives

Use all 32 sets of saved networks with unchanged signal choices. Each gets a new simulator stream starting at 93,000,000 + 1,000 × checkpoint index using the original stream offsets. No training, selection or parameter changes. Verify each weight digest against the original training ledger. Check all three reference policies against the C++ simulator.

Each checkpoint sees 1,024 new lives with the ordinary switching probabilities, remedies and 96-step cap. Reuse the same underlying draws across the four sensor encodings and policy references. There are 32,768 underlying lives and 131,072 learned policy runs. Primary descriptive comparisons are the two paired gains in mean survival over their original two-input core. That core has the same weights and the same observations as the deployed null model. Also report switching net on 4,096 new histories and matched net on 2,048 new pairs per checkpoint. Net in the CSVs is a fraction. Multiply by 100 for points.

Summarize over all 32 checkpoints, with nominal percentile intervals from 20,000 bootstrap resamples of checkpoint means or paired differences. These are new environments for the same networks. The original confirmation means covered 16 checkpoints, so the two summaries have different denominators.

## Separate exploratory test of predictable errors

Use the original frozen core and the two existing conditional ranking rules on 8,192 fresh all-accept histories per checkpoint. Compare rankings at the query only. No ranking in this diagnostic can change a deployed network or the survival measurements.

- **clean** uses the original joint cue X. Together A and X reveal delay.
- **noisy** replaces X with a uniform draw on half the queries in expectation.
- **noisy_echo** adds a competing stream containing the number of earlier mistakes capped at three. This is a summary of observations already available to the network.
- **noisy_shuffled** permutes that summary inside each A,B context and sample half, preserving its frequencies while breaking its connection to individual histories.
- **noisy_balanced** gives the competing stream four nearly equally frequent values by ranking prior mistake totals with random tie breaking in each context and half. This checks whether unequal frequencies explain a preference for the summary.
- **echo_only** replaces X entirely with noise while retaining the clipped summary.

The methods use the same split into two sets of 4,096, the same eight candidate positions and the same context. Report first-place counts for the genuine cue and the competing stream. The residual score and original screening threshold are also recorded. A top rank alone cannot demonstrate deployment, validation or a survival benefit. Existing history can be useful to an imperfect network even though it contains no new observation.

## Reproduce

From the HCWM_23 directory use `JOBS=4 bash fresh/run.sh fresh/replay` with a new destination. The program checks the original input and output hashes before loading weights. It writes checkpoint-level results and summaries with a checksum manifest. Follow the [original environment requirements](../PLAN.md#reproduction).
