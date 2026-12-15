# HCWM 3.28 execution record

[Source and criteria](https://github.com/CharithL/World-model/commit/baa654eb1fc5ffe4db470c266d0c498a73f8ec5c) published and verified on hcwm-23 before execution on 15 December 2026. Four workers ran eight fits on 32,768 training histories. All 65,536 evaluation histories were shared between comparisons. The [first outputs](https://github.com/CharithL/World-model/commit/5289756f2ce5d901829dda1bb667b0536f3ba00a) were verified before replay. A separate three-worker run matched every table, the model ZIP and the checksum manifest. Identical input and split-stream checks passed. No program changes or additional training after inspection.

From experiments/HCWM_32_314 use a clean directory.

```bash
JOBS=3 bash study328/run.sh study328/replay
(cd study328/replay && sha256sum -c ../results/outputs.sha256)
```

Use Selector.load from study328/policy.py with an extracted named NPZ or BytesIO containing one member of the archive. Each matching text file contains the twenty training losses.
