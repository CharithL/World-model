# HCWM 0.7 — sensory discovery by motor exploration
Python 3.10+, NumPy, pandas for summary. On Linux run
    export OPENBLAS_NUM_THREADS=1
    python pilot.py
    python study.py
    python follow.py
    python check.py
These overwrite corresponding CSVs. No prior weights or other archives required. All data are synthetic.

## What the agent inherits
36 receptors, 16 motor channels with two polarities, trial boundaries, a binary latent-state bias, a linear sensory readout per actuator, thresholds for reliability, redundancy and edge pruning, the residual update, and a model of how clamping works. No names, factor count, correct motor mapping, sensory mixing matrix or adjacency supplied to learning code. Fixed random exploration is not evolved. Only post-action observations and self-generated commands drive learning. The environment resets between trials. The experiment does not simulate embryonic development, vision from pixels, survival or general intelligence.

## Worlds
Each seed draws a permuted acyclic additive network of 4–8 binary factors with one or two parents per nonroot. Parent absolute coefficients sum to .76. Each trial randomizes one signed motor. 13 have effects with duplicates and unknown polarity; three have none. Each effective command perfectly sets one underlying variable. Responses are dense linear mixtures plus three Gaussian nuisance sources and sensor noise SD .10. Noise test SD .35. Nonlinear adds cyclic pair products; parity hides all individual terms. Missing disables all commands for one variable. Main and stress runs share underlying mixing and graph per seed. Pilot seeds 0–99; revised seeds 100–199; nonlinear follow-up 200–299.

## Learning and scoring
8192 trials per seed. For motor j, estimate d by iterative normalized delta learning on first 75% of its trials to recover command polarity from receptors x. Update proportional to mean x*(command - d dot x) minus .005*d. Select by remaining accuracy >=.78. Merge readouts with absolute signed-output correlation >.86. Pilot used fixed .7 step for 90 passes; update changed after numerical instability to .9/(largest input second-moment eigenvalue+.005), 180 passes. The coactivity comparison uses raw mean x*command. Shuffled shifts motor labels one trial. The implicit supervision is the motor signal itself.

Build total influence by averaging learned states times motor traces, learn direct weights through iterative residual correction, and fit a receptor decoder by least squares. Evaluate every pair of simultaneous working controls on distinct factors, never trained together. Exact expected signals are computed by summing all binary configurations, cross-checked against propagation for latent means. nrmse = RMS prediction error / RMS true mean signal. Lower is better, 1 corresponds to zero predictions. Additive baseline regresses receptors directly on motor traces, not on hidden labels. Independent 1024 passive samples match discovered states to true factors up to permutation and sign for evaluation only. Recovered fraction requires >=95% sign agreement after alignment. Exact graph means all signed edges and correct size, not identical weights. The missing-variable test scores against full ground truth.

Follow-up compares linear decoding with a decoder given all quadratic terms, marginalizing over learned states by enumeration. This is a designed remedy and expensive for larger graphs. No labels used during fitting. The follow-up changes both decoder and propagation to support joint moments. No confidence interval implies generality beyond the generator. Pilot performance and revised performance are on different seeds; update size and iteration count both changed.
