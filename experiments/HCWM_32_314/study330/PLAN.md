# HCWM 3.30 | How much history is really necessary?

Freeze [3.29](../study329/README.md). It beat an eight-step voting rule on identification, though the vote did better on opposing intervention rankings. Can one decisive observation account for the performance? This is a new test of the existing solution, with no further fitting.

## Comparators on the same evidence

Recover all four dense predictors, their shared decoders and the original 3.26 base regression. For each step turn the two predicted outputs of each channel's own learned decoder into signs. Call an observation decisive if exactly one predicted pair matches both realized outputs. When this occurs, save which channel matched and the sign of command times movement. This takes two bits plus a flag for whether a match has occurred. At query change the channel if that sign has changed. If nothing was decisive, give zero mixing weight and half identification credit. This rule is called recent. It reuses the very same trained decoder. It cannot see the true identity, future actions or switch laws. Compare it with the following.

- The frozen online recurrent selector and its one-step reset.
- A recurrent copy reset just before each decisive match, so that evidence before the latest match cannot contribute on matched trials.
- A version of recent that always stays with its latest matching channel even if movement changes.
- An additional bound that uses the exact hand-coded action rule in place of the learned decoder. Give it the same movement rule as recent. The fixed eight-step counter is also included. Both are given more design knowledge.
- To compare the effects of confidence, score the original signed mixing weights and their hard signs on intervention rankings. Identity depends only on sign.

## Two conditions

Use fresh episodes on the eight original test pairs only, 8,192 episodes each. No test-specific training. The familiar condition uses .25 body switches and .04 movement sensor reversals per step. Construct a matched second condition by exchanging the sequences of switch and reversal increments. Initial channel and sensor polarity, both streams of scores, commands, reported movements, current candidate snapshots and interventions stay identical. The second condition has .04 body switches and .25 sensor reversals. Only the active outcomes available in history and the true current channel may differ. Recompute the frozen value forecasts on that history. Confirm matched input invariants and exact agreement when the histories are identical. Treat the two conditions as paired. No claim of generality across other environments.

## Criteria

Require the familiar-condition lower 95% paired t bound above .70 on channel identification, above .03 on improvement over last-step reset, and above .55 on both opposite-order answer outcomes for replication. For evidence of a useful benefit beyond the latest informative event require positive lower bounds over recent and the recurrent copy reset at each match on identification in both conditions. Also require a positive lower bound over recent on the equally weighted mean of the four opposing intervention outcomes in both conditions. Report shifted-condition gain over staying with the last matching channel separately. Use eight pair means, each averaging four archived fits. Nominal intervals. A failure to outperform a simpler rule does not prove identical algorithms. Keep any loss of performance when the switch rates change.

From experiments/HCWM_32_314 use 'JOBS=4 bash study330/run.sh study330/results'. Use JOBS=3 in a fresh directory for replay. Publish plan and runnable source before testing, preserve every pair and seed and publish results before replay.
