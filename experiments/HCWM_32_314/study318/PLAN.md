# HCWM 3.18 | Repair by predicting changes in local coordinates

## Engineering question

Can the system handle a controller change when it has separate passive calibration data for each body? This deliberately relaxes the 3.16 requirement of an entirely unfamiliar controller. A successful result is a calibrated repair. It cannot establish zero-shot transfer or independent emergence of Level 9.

## Design fixed before execution

Publish and verify this note and the source first. Use fresh data and all 12 adjacent pairs of 3.1 controllers. Freeze the base bodies and all 3.14 monitors. Keep the same 32-trial episodes, two common external tasks, four possible eight-unit inversions and stakes as 3.16. Take 32,768 new test contexts per pair. Both channel orders and both routes are evaluated. In addition, start each episode with a random controlling channel and switch with probability .25 before later decisions. Score the first trial of each actual switch separately. Include every pair. Use the same task and event filters, control inputs and paired inference as in 3.17. Score scaling is now estimated on 32,768 calibration cases from three bit-readout tasks. Test stimuli, rollouts, sign masks and calibration are regenerated with fixed seeds.

1. Learn one local map per body from 32,768 calibration pairs of pre-response hidden states and the three *unperturbed* public output scores. No intervention outcomes, downstream weights, majority trials, parity trials or test labels enter the fit. The three-output regressor is a tanh MLP with widths 32, 64, 32 and 3 and a linear output. Train 22 epochs by squared loss with the archived optimizer. Normalize each output by its calibration standard deviation and clip to [-5,5].
2. Apply the known proposed sign change to a copy of the hidden state. Predict the new scores as the current visible scores plus the map's prediction at the modified state minus its prediction at the original state. Use the original sign rules and the supplied payoff to choose. The calibration command matching the realized movement selects the active channel. This rule and the association of maps with physical channels are engineered. Test states are never fitted, and test bodies never execute a branch to supply a prediction to the decision code.
3. Compare against delayed, direct and score-only policies on the same cases. They do not receive the new calibration fit. Include a pass-through control that uses current scores without a change, the wrong body’s map with the same per-body scaled inputs, the calibrated map without the residual correction, and a native monitor given two copies of its active body. The wrong-map test checks body specificity. These comparisons measure the performance of systems with different resources. They do not establish a special learning mechanism.

## Decisions

Use nominal paired 95% Student intervals over twelve pair averages. On each of the four majority/parity by answer/check cells, require all eight lower bounds to clear threshold. The repaired system must exceed 70% partner accuracy, 60% both routes correct, and 70% immediate switch accuracy. It must also beat each of delayed, direct, score-only, unchanged scores, and wrong map by more than five percentage points on partner trials. At least 30 eligible examples per cell per pair and 30 switch cases are required. No repeated sampling to pass. Report native and plain-map comparisons descriptively, including where they outperform the proposed method. Also report accuracy of post-change event predictions across all task trials without conflict selection.

## Reproduction and interpretation

Run `bash study318/run.sh` from the parent directory. The output includes one archive of 24 local maps and seed, pair and summary CSVs. Counts repeat in mirrored seed rows. Task 1 is majority and 2 is parity. In the repaired system, exchanging the two monitors' viewpoints is symmetric by design. The familiar and partner means must coincide after pairing. Any gain trades universal transfer for separate calibration and an explicit mechanism for choosing the controller. Retain negative results. No consciousness inference follows.
