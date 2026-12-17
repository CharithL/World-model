# HCWM 3.45E-N | Reproduction record

[Verified source](https://github.com/CharithL/World-model/commit/f7f897c14419eea1ad76898a651cce3b41096819) · [Verified first outputs](https://github.com/CharithL/World-model/commit/e29c079886ebebf1c13cfdd94f379c6c6a83d46d) · [Comparison](compare.log) · [First log](results.log) · [Replay log](replay.log)

Python 3.12.16 and NumPy 2.3.5. Two separate exhaustive single-threaded executions used integer scores in units of 1/200. All five CSV files, the manifest and the log matched exactly.

The first archive was verified against GitHub before replay in a separate fresh directory. The recursive byte comparison, log comparison and SHA-256 checks all passed. Identical replay outputs are represented by [the shared manifest](results/manifest.sha256). This checks reproducibility on the same inputs. A fresh confirmation is a separate question.
