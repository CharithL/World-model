# HCWM 3.21 | Can an agent track control when movement feedback disappears?

## Question and design boundary

Can the frozen 3.20 selector track the currently controlling body with degraded or missing movement feedback? Does learning to give recent evidence separate weight help? The controller identity is the active physical channel in a pair. Joint identity requires both the channel and its matching map. This is a functional tracking test. Two candidate maps are still supplied and the bodies are simulated.

This note and all runnable code must be published and verified on GitHub before execution. Record errors and publish any changes before retrying. Keep the plan fixed. No post-test tuning.

## Models and data

- Use new simulation and routing seeds for all 24 bodies. Retain the four training pairs and eight evaluation pairs from 3.20. These pairs have previously been examined. The episodes are new. Use 8,192 episodes of 16 observations plus a final decision per pair. The same 65,536 evaluation episodes are reused across conditions. Controller order and map order are independently shuffled in every episode. Candidate maps are the frozen 3.19 maps. Use the same train/test task and intervention splits as 3.20.
- Compare four archived 3.20 selectors with four newly trained temporal selectors and four matched direct policies. The old selector averages history without regard to order. The new models concatenate means over 16, four and one latest steps after the shared per-step network. A second network of widths 27, 24 and 1 processes each candidate. Current movement and command are available separately. The selector has zero in the payoff input until it chooses a candidate. The direct policy receives the candidate payoff margin and averages four outputs. Train on the same 16,384 acting returns for both new architectures. As in 3.20, no identity labels. Use 18 epochs, batches of 256 and four paired initializations. Seeds and optimizer schedule are fixed in code.
- Independently draw a training feedback condition per example per epoch, uniformly from six modes. These are clean, 20% independently flipped, current movement missing, last nine movements missing, all movements missing, and last nine movements plus the last eight answer and check observations missing. Zero indicates unavailable feedback. Predictions and motor commands remain visible. Actual final answers and checks are never available to the selector. No controller receives the switch indicator or hazard.
- Compare with following only the current movement (half credit when absent), holding the last reported channel (half credit if none), giving the new model the correct map for its chosen channel, and providing both correct channel and map. Reversing observation order for each sequence probes whether recency matters. The old versus new comparison also changes training exposure and parameter count, so it cannot isolate architecture alone.

## Tests fixed in advance

The standard channel process starts uniformly and switches independently with probability .25 at every subsequent step. Score every episode for identification, then separately score decisions on conflicts where only answer or check differs using the 3.16 stakes and goals. Report channel and joint accuracy, conditional map accuracy, stable trials versus immediate switches, and paired comparisons.

1. Use reliable movement, 20% random errors throughout, or just the current movement reversed. The last is a deliberate conflict test and is descriptive.
2. Suppress the last 1, 5, 9 or 17 movement signals including the current one. The previous 16 answer/check observations remain visible. In the blackout comparisons suppress the corresponding 4, 8 or 16 past realized outputs as well. The system continues to see candidate predictions and commands. For independent switches and no informative observations since the last known channel, even perfect retention of that channel yields expected accuracy at most .5 + .5 times .5 raised to the number of hidden transitions. For all 17 signals absent with all outcomes hidden, the initial assignment is also unknown and expected channel accuracy is .5. Thus persistence can look accurate on stable trials while failing at switches.
3. For the controlled comparison, keep the first eight steps unchanged and suppress movement from step nine onward. In the stable branch, retain the last visible channel. In otherwise identical branches switch once without warning at 0, 1, 2, 4 or 8 observed outcome steps before the final decision. Supply the answers and checks from the controlling channel. At lag zero the switch is in the final unobserved step. Repeat the stable and eight-step switch comparison with all post-prefix realized outputs suppressed. Assert identical inputs and predictions between observationally identical twins and complementary accuracy. This comparison estimates recovery over different switch lags at a fixed query time.

## Decision rules

Average initializations within each evaluation pair, then compute nominal two-sided 95% Student intervals across eight pair means. Use paired differences. Do not treat repeated conditions, training seeds or episodes as independent agents. Require at least 30 conflict cases and 30 actual switch cases in each task/event cell. Intervals are unadjusted and conditional on the shared training sample. The following are lower-bound thresholds. Report each separately and require all 12 to claim robust tracking across these tests.

| Group | Required lower bounds |
|---|---|
| Clean | Joint above .90 |
| Interruption | Channel above .65 for one missing signal and .55 for nine. Joint above .50 for nine. At nine the channel advantage over the frozen selector and over reversing history must each exceed .03. |
| Controlled recovery | Stable and eight-step post-switch channel accuracy each above .60. Eight-step improvement over the invisible last-step switch above .20. |
| No movement at any step | Channel above .55, joint above .50, and channel advantage over the complete blackout above .05. |

Other results are descriptive. There is no expected ability to detect a switch with literally no distinguishing observation. The direct policy is scored on decisions and has no identity output. The use of mean windows and supplied candidate models limits any inference about autonomous self-modelling.

## Replay

From the parent folder, run `bash study321/run.sh`. Results include CSVs of pair averages, intervals and criteria plus a ZIP of per-initialization measurements, eight trained networks and loss traces. Use task 1 for majority and task 2 for parity. The identity table leaves inapplicable entries empty. The controlled switch branches are not part of the random-switch subgroup analysis.
