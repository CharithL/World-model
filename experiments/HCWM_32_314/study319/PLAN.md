# 3.19 | Can the repair use only the original 3.16 warm-up?

The plain local map did slightly better than the prespecified 3.18 correction. This is a follow-up on fresh test cases and an exact replay of the original failure. Publish all code and this note on GitHub before execution.

## Primary repair

Keep the 3.18 architecture and 22 epochs. Fit each map using only the 8,192 original 3.16 warm-up states and three ordinary scores per state. Those samples previously served only to set score scales on bit task 0. Ignore their disturbance outcomes. The new fit changes what is learned from those observations, without requesting more observations. Use the same local maps for both evaluations. Neither test set is used to select weights. The fresh set has independently seeded external conditions and neural disturbances, with the same 24 frozen base networks. The original set was already examined in prior studies. It tests recovery on exactly those cases and is not independent validation.

Apply the known sign inversion on a copy of each local state, then use its learned score predictions directly without any residual adjustment or current scores. Choose the body whose calibration command matches the observed movement. A mismatched-map control switches the two calibration maps. We also compare to the larger 3.18 plain maps, the original delayed, direct and preference controls, and the recorded seed counts and performance from 3.16. As in 3.16 the checking query uses the shared answer as the goal to isolate checking. Thus the model receives no future answer as a feature, but the task designer sets a goal that coincides with it for this analysis.

## Criteria

Retain both 3.16 tasks and both isolated event categories. Confirm counts and all three frozen control policies on the original cases before interpreting. Require the original delayed, score-only and direct partner, joint and switch results to match within .000002 per seed. The controller's familiarity direction is mirrored within each of 12 independent pairs. As in 3.18, require 30 cases per cell per pair and 30 switch cases. Report nominal paired 95% Student intervals across pair averages.

For each of the four task and event combinations, require lower endpoints over 70% for partner accuracy, 70% for immediate switch accuracy and 60% for both routes correct. Require over five points advantage on partner accuracy over the original delayed, direct, preference and wrong-map controls. Assess all 28 criteria separately on the replay and the fresh sample. The larger map comparison is descriptive. No retuning or seed replacement.

## Limits

This is a calibrated engineering solution with access to unperturbed public scores during warm-up and an explicit binding of maps to channels. It tests neither completely unseen bodies without calibration nor independent reflective emergence. It requires the proposed change to be known, and assumes reliable opposite calibration commands. The original 3.16 results and 3.18 calibration remain intact.

Run `bash study319/run.sh` in the parent directory. The script uses the original 3.16 C++ source for the replay and a separately seeded variant for the fresh sample. It creates maps.zip and two directories of aggregate and per-seed results. Retain the protocol and record results separately.
