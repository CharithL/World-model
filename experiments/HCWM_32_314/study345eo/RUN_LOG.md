# HCWM 3.45E-O | Reproduction record

[Verified source](https://github.com/CharithL/World-model/commit/ff196b172633f70ec712faa38abd604ce5731064) · [Verified first outputs](https://github.com/CharithL/World-model/commit/8ff7673caef25f4d30b7e46e64e760d263fb77a8) · [Comparison](compare.log) · [First log](results.log) · [Replay log](replay.log)

Python 3.12.16, NumPy 2.3.5. Four workers on the first run and two on replay. All 16 initializations, splits and fit schedules reproduced. The 20 CSVs include all fitted parameters, sufficient counts, schedules and scores.

The first archive was verified against GitHub before replay in a separate fresh directory. The recursive byte comparison, log comparison and SHA-256 checks all passed. Identical replay outputs are represented by [the shared manifest](results/manifest.sha256). This checks reproducibility on the same inputs. A fresh confirmation is a separate question.
