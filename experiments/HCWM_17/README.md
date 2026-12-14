# HCWM 1.7 | Temporal structure, motor signals and hidden sources

## Main result

Across 48 paired random worlds, two independent processes had identical temporal statistics. Matching motor commands raised the mean absolute correlation between those sources and separately assigned network units from 0.9118 to 0.9962. The paired increase was 0.0844 (95% bootstrap interval 0.0610–0.1089). The corresponding share of single-source perturbation energy in the matched unit rose from 84.24% to 99.68%. Shuffled motor signals gave 84.50%. The high baseline correlation partly reflects choosing the best unit for each source on calibration data. A random rotation in just two dimensions often has a large component along a true direction. The paired comparison and perturbation measures are more informative than a single correlation.

## What was simulated

All worlds have 100 sensor channels and five Gaussian autoregressive sources. The next value of each source is its previous value times rho plus a standardized random innovation times sqrt(1−rho²). An exploration command contributes 0.8 of the innovation to source 2, with 0.6 independent noise. A separate measured external pulse similarly affects source 3. Sources use zero-based indexing. Sensor readings are random linear mixtures plus independent Gaussian noise with SD 0.065. Five is a simulator parameter. The network receives 100 measurements and, depending on condition, the command and/or pulse signal. It has 12 units throughout. No source counts or source labels enter synaptic fitting. Actions are supplied random motor variation. There is no learned policy, embodied animal, selection or semantic object recognition.

Each world uses 16,384 time points, with 4,096 for sensory learning and the remaining 12,288 for timing and motor learning. Two fresh sequences of 4,096 time points provide unit matching and testing. Each sequence discards a 256-step warmup. The same 48 seeds are paired across worlds and models. Do not count variants as independent replications.

- Distinct uses persistence 0.94, 0.78, 0.53, 0.29 and 0.08.
- Tied changes sources 1 and 2 to 0.65. The motor command targets only source 2.
- Equal sets all five to 0.65. One motor channel cannot orient the whole remaining space.
- Oblique makes adjacent sensory patterns overlap and renormalizes them, preserving the tied dynamics.
- Confounded makes the command depend on the unrelated disturbance of source 0. Independent commands are restored for calibration and test, so that unit alignment here measures transfer under distribution change.

The first four worlds have the same conditional law of motion for a given command within each matched scene. Models compared in a world get identical sensor readings. The action cue in the comparison is access to a command copy. It does not change the scene being replayed.

## Learning assumptions

The first layer inherits a reconstruction-error learning rule similar to HCWM 1.6. Each weight uses the product of a sensory residual and unit activity, plus decay. Forward and feedback weights are tied. The second layer accumulates symmetric pairwise temporal correlations at lag 1 alone or at lags 1, 3 and 8 with weights 1, 0.6 and 0.4. The command channel accumulates correlations m between command and sensory-layer activity. The extra pairwise drive is 6 times the outer product of m with itself. The external disturbance uses the same rule. A supplied ordered lateral competition routine with weight normalization iterates 240 times. The implementation uses batch matrix operations including triangular suppression of shared directions. This approximates a spectral method and requires coordinated inhibition and normalization. It is biologically inspired, not an exclusively two-neuron learning rule or a demonstration of autonomous development. No explicit eigendecomposition or backpropagation trains the network. QR generates the environment. Assignment uses true labels only after training.

The models are sensory only, one lag, several lags, several lags plus an unrelated external pulse marker, command-only second layer, several lags plus the command (combined), shuffled command, and both markers with timing. Command-only still uses the trained sensory layer. The combined model scored 0.996, 0.996, 0.820, 0.818 and 0.906 over all sources in distinct, tied, equal, oblique and confounded worlds. High alignment in favorable conditions depends on orthogonal mixing and linearity.

## Evaluation

A one-to-one assignment maximizes absolute source-unit correlation on calibration data, then the same units are scored on test data. Sign and order are arbitrary. Isolation is the fraction of squared output change in the assigned unit after changing one source by one while holding all others and noise constant. The linear map makes the exact difference available algebraically. This is sensitivity of a representation, not accuracy of causal decisions. The main contrast and exploratory checks use 20,000 paired population resamples, with unadjusted percentile intervals.

The equal-rate rotation check in chart.py verifies that rotating an equally persistent pair preserves passive observations when the mixing matrix is rotated accordingly. Holding the specific action target fixed breaks this symmetry. No single passive observation can determine which rotated direction an unseen actuator would control.

## Action-effect follow-up

The target is the change in all sensors caused by increasing the present command by one unit with the same disturbances, initial conditions and future commands. The immediate target is 0.8 times sqrt(1−0.65²) times mixing column 2. It decays by 0.65 per step. chart.py checks this formula against paired rollouts. The network estimates its initial response by averaging unit activity times the command, then projects predicted activity back through the learned weights. Relative error is the Euclidean norm of the prediction error divided by the true response norm, averaged over worlds. Zero prediction scores 100% error. At step seven the true norm is only about 0.030 versus 0.608 initially. Small residual errors can therefore produce large relative errors.

The exploratory follow-up uses 48 new seeds and one shared sequence per seed. The observed motor command is 0.8 times an external disturbance plus 0.6 times independent exploration. The latter is logged separately with its gain known. Multiplying by the independent signal divided by 0.6 isolates the exogenous component. This is an instrumental-variable assumption supplied by design. The learner does not discover a valid instrument. Independence and absence of other direct pathways are essential.

| Correlation used | Dynamics | Immediate | Step 3 | Step 7 |
|---|---|---:|---:|---:|
| Whole command | Independent units | 44.9% | 89.9% | 254.8% |
| Random component | Independent units | 8.5% | 65.9% | 392.0% |
| Whole command | Coupled units | 44.9% | 130.0% | 552.0% |
| Random component | Coupled units | 8.5% | 12.6% | 34.9% |

Independent units learn one lag coefficient each. The coupled model uses a full one-step linear transition, updated by presynaptic activity times postsynaptic prediction error for 120 batch iterations. This estimates future response under the simulated dynamics. The full transition handles mixtures of different timescales, but also propagates error from a biased initial estimate. Transfer to nonlinear dynamics, hidden action pathways, unknown delays and unobserved confounding without an independent action signal remains open.

## Reproduction and files

Run bash run.sh with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3 and Matplotlib 3.10.8. The archive contains experiment.py and analysis.py for the original plan, follow.py for the exploratory action test, and chart.py for checks and plotting. units.csv and effects.csv are per-world main results. mean_all.csv and contrasts.csv summarize them. In contrasts.csv comparator combined denotes the raw combined mean, and other rows are paired combined minus comparator differences. The multi effect readout uses the real command after representation fitting even though its representation has no motor channel. Shuffled effect readout uses a shifted command as a negative control. exploration.csv and follow_intervals.csv report the follow-up separately. The absolute false response along unrelated source 0 appears as spurious. The true source projection appears as actual_axis.
