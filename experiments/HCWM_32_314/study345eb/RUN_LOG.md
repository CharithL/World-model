# HCWM 3.45E-B | Execution record

1. Published [b723eeaf64de40d390d17becfead699157619bd4](https://github.com/CharithL/World-model/commit/b723eeaf64de40d390d17becfead699157619bd4) on hcwm-23. Read back all 13 changed files at the commit and branch. Verified the head before the first command. The embedded finite-difference gradient test passed. [First log](first.log)
2. Ran all 32 seeds with six workers in a fresh directory on x86_64 Debian 13 with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and single-threaded BLAS. No code changes or retries. Saved each of six neural parameter sets per seed and the fitted tables. [All data](results/) · [Manifest](results/manifest.sha256)
3. Published [972c6ffe75d76a21d5dd1880a4eb2b95883be825](https://github.com/CharithL/World-model/commit/972c6ffe75d76a21d5dd1880a4eb2b95883be825). Read back the 42 changed files, verified the branch tip and rechecked study sources and manifest before replay.
4. A clean [replay](replay.log) with the same seeds matched all 38 output CSVs, the manifest and the console log byte for byte. [Comparison](compare.log) · [Parameter reload](reload.log). The separately loaded weights regenerated 2,688 saved seed, model and metric combinations. Both checks share implementation code. Neither is an independent implementation or a fresh-seed confirmation.

Manifest SHA-256 is `3e96e51a3df374dec43bb328da178dda8ae3895308f1d32dbbd9e2497263d7fc`.

Use the output commit above and the [run guide](README.md) to reproduce. No study job remains active. Keep all eight failures. A later researcher request authorizes a separate overnight continuation with the same publication sequence. [Interpretation](RESULTS.md)
