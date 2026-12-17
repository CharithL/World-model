# HCWM 3.45E-E | Execution and replay record

1. [8011d20a930bc35089ba99cc5af297cdcaaa91c6](https://github.com/CharithL/World-model/commit/8011d20a930bc35089ba99cc5af297cdcaaa91c6) froze the protocol, sources, hashes and restart instructions before execution. All ten changed files matched the remote commit and branch.
2. The first attempt passed all source hashes and the gradient check, then stopped while formatting the descriptive channel permutation. Eighteen workers had written parameter files. [e8d0d7e0362d79e03e3fe09722e70e105cc0a627](https://github.com/CharithL/World-model/commit/e8d0d7e0362d79e03e3fe09722e70e105cc0a627) preserves the log, partial manifest and all 18 partial files. [Failure record](FAILED.md). No criterion was scored and none of those files was reused.
3. [9bc44a67a63dedd05438e7cab46ce13b65b27e2c](https://github.com/CharithL/World-model/commit/9bc44a67a63dedd05438e7cab46ce13b65b27e2c) changed only the ambiguous NumPy truth test in the reporting formatter to an explicit length test and updated the source hash. It was verified before a fresh run.
4. The corrected [first run](first.log) completed all 32 seeds with six workers using Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 on x86-64 Linux with single-threaded numerical libraries. [a2c938c61efea6614836158ac54cc0495e6d9a09](https://github.com/CharithL/World-model/commit/a2c938c61efea6614836158ac54cc0495e6d9a09) archives all 32 parameter files and six aggregate files. All 40 changed files were read back or checked by blob identity before replay.
5. A separate [replay](replay.log) matched all 37 CSV files, all parameters, the manifest and console log byte for byte. [Comparison](compare.log).

The output-manifest SHA-256 is `d48e9872ca974e01c343823f643e0627a16ccb83bb7050d6c3c5c1484d6e899e`. The first and replay log SHA-256 is `f38f7e9c8c182bbc5f7bd5263cb4316f6e47268dfc3b852b4585d78ccdcf171d`.

The replay is a reproducibility check using the same implementation and environment. It is not an independent implementation or fresh-seed confirmation. No E-E job is active.
