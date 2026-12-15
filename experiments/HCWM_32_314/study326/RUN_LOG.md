# HCWM 3.26 execution record

On 15 December 2026 the [plan and sources](https://github.com/CharithL/World-model/commit/4c39f433d49e9f6b6b8e0255a3f0685b68244a0b) were verified on hcwm-23 before compilation. Four workers ran the [initial study](https://github.com/CharithL/World-model/commit/207ff5bd9af73b35aa5f6ce121e86a4ee2889858). The original outputs were committed before the separate three-worker replay. All four CSV tables, fitted model archive and output manifest matched byte for byte. Channel permutation checks passed. The two halves of the training sample contain 16,384 cases each. No post-test changes were made to the code.

From experiments/HCWM_32_314 use a fresh output path.

```bash
JOBS=3 bash study326/run.sh study326/replay
(cd study326/replay && sha256sum -c ../results/outputs.sha256)
```

In models.npz, base0, base1 and base2 hold means, scales and coefficients. The fixed, short and long arrays are the fitted mixing coefficients after scaling. Use study326/study.py for the feature order and prediction functions.
