# HCWM 3.30 execution record

On 15 December 2026 the [plan and executable source](https://github.com/CharithL/World-model/commit/89f424d0046d2614adaea649f00459ac3cfc95e2) were published and verified on hcwm-23 before compiling. The 3.29 dense archive and 3.26 base regression were hash-checked. Four workers generated the new simulator streams. No weights changed. The [first results](https://github.com/CharithL/World-model/commit/3c3d05ac1871148d8475dea64823ad5fed809d43) were verified on the branch before a three-worker replay. All four CSVs and their manifest matched byte for byte. Paired movement and identical-input controls passed.

From experiments/HCWM_32_314 run the following in a clean copy.

```bash
JOBS=3 bash study330/run.sh study330/replay
(cd study330/replay && sha256sum -c ../results/outputs.sha256)
```

No new parameter archive is needed. The frozen prior fits are in study329/results/models.zip and study326/results/models.npz. Across 3.25–3.30 the environment used Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and g++ 14.2.0. Native compiler flags can affect numerical results on other CPUs.
