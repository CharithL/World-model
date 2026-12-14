# HCWM 1.0 | Does predictive learning preserve moving identities?
Reproduce from this folder using Python 3.10+, NumPy, pandas, matplotlib. On Linux:
    export OPENBLAS_NUM_THREADS=1
    python sim.py
    python analyze.py
    python probe.py
    python verify.py
    python plot.py

## Learning
120 seeds (100–219), each with 4 x 96 parallel streams of 72 steps = 27,648 training observations per model, or 3,317,760 across seeds. Mini-batch mean of local updates. Parallel arenas share weights, not hidden states. Networks start from identical random weights within seed. The retina receives two 8 by 8 channels (light and signed appearance) plus a local chemical signal, two motor values and noisy two-axis self displacement. 2–5 colored sources drift in a continuous periodic arena. Speed and contact dynamics are simulator-only. Object pairs swap velocity on close approach. An exploratory motor reflex responds to nearby brightness plus jitter. Energy changes with motion, metabolism and local chemical exposure; depletion can gate motion and learning but survival is not optimized or a main endpoint. No action policy learning. No object code, center, velocity equation, segmentation, assignment, token or object count goes to Net. The simulator creates two opposite-tint test sources; identities used for scoring only.

128 randomly mixed leaky units with global subtractive competition and fixed random recurrent connections. Afferent weights adapt by Oja-like local postsynaptic decay plus normalization. Output weights adapt by activity times next-frame pixel error with step normalization. Target is the next noiseless sensory frame when visible. Blackout blocks retina and chemical signal; no target from inside blackout. After an unstable pilot we normalized the output update, reduced afferent rate and reset state before testing. No backpropagation. The fixed control freezes hidden weights, not its readout. Static removes recurrence, retains input adaptation and output learning. pass_train trains the plastic model on pass-through physics. Snapshot copies the final visible image.

## Main assay
512 fresh scenes per seed following 16 observed steps. Same scene scored at 0/2/6/12 blind steps: forecast is for one step after the most recent input. Gaps are repeated measurements. For binding, take the dot product of predicted signed image with true minus appearance-swapped image. Positive selects correct assignment, zero half. Exclude targets closer than 1 unit. This is a restricted two-choice score. The positions are supplied only to evaluation, so it is not free localization. Foil uses whole-image squared distance and can be affected by distractor overlap. Moved requires both targets to have moved >1.5 units from last visible locations. Contact scoring forks identical final visible scenes and holds motor commands fixed. Compare squared error on actual vs pass-through final images if contact altered the frame enough. Compare models trained on either physics: absolute preference for the collision outcome can reflect trivial image differences. No evidence of learning general causal mechanisms from this comparison alone.

## Independent earlier-frame probe
probe.py retrains the same plastic and fixed networks and uses separate scenes. Fit a fresh ridge decoder per network and gap on 1024 scenes to reconstruct last visible signed retinal image from hidden state. Evaluate old pairing in 512 other scenes per seed; exclude pairs with squared difference <=1. No objects supplied during fitting. Probe is offline and uses privileged access to hidden states. It can magnify weak residual traces. It does not measure a capability independently expressed by the agent. Strong fixed control implies that residual pixel memory can be a property of random leaky recurrence.

## Outputs
runs.csv per seed and control, results.csv weighted estimates and 95% percentile intervals resampling 120 seed clusters 4000 times, probe.csv per seed and gap. Empty fields mean no eligible cases. memory.png contrasts different readouts and test samples. Analysis exploratory, no multiple-comparison correction. verify.py tests blackout invisibility, counter-image arithmetic and row counts. Different scoring and tasks prevent a direct percentage comparison to HCWM 0.9.
