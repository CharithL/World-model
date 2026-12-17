# HCWM 3.45E-L | Reproduction record

[Verified source](https://github.com/CharithL/World-model/commit/6878be963df3b645941dd7b621679c53ebfdfea9) · [Verified first outputs](https://github.com/CharithL/World-model/commit/456b60b25e0891097c074a3b8fc5e1985338813d) · [Comparison](compare.log) · [First log](results.log) · [Replay log](replay.log)

First run with four workers and a two-worker replay on Python 3.12.16 and NumPy 2.3.5. The 21 CSV files include 16 parameter records and the exact reader split. Both runs passed the derivative check and completed all 16 seeds.

The first archive was verified against GitHub before replay in a separate fresh directory. The recursive byte comparison, log comparison and SHA-256 checks all passed. Identical replay outputs are represented by [the shared manifest](results/manifest.sha256). This checks reproducibility on the same inputs. A fresh confirmation is a separate question.
