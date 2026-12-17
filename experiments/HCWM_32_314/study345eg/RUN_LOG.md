# HCWM 3.45E-G | Execution and replay record

1. [adeb6051074c88ac621e66c41ea90679e97beaf6](https://github.com/CharithL/World-model/commit/adeb6051074c88ac621e66c41ea90679e97beaf6) froze the protocol, sources, hashes, seeds and 20 criteria. Every changed file matched the remote checkpoint and branch before execution.
2. The first run completed seeds 300–331 with six workers using Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 on x86-64 Linux with single-threaded numerical libraries. There were no source changes, retries, exclusions or seed replacements.
3. [fa706647271902b342ade840e03cba0bce9f91ca](https://github.com/CharithL/World-model/commit/fa706647271902b342ade840e03cba0bce9f91ca) archives all 32 parameter files, scores, summaries, decisions, manifest and [first log](first.log). All 32 large files were verified by blob identity and every aggregate file by content before replay.
4. A fresh-directory [replay](replay.log) reproduced all 35 CSV files, every parameter, the manifest and console log byte for byte. [Comparison](compare.log).

The output-manifest SHA-256 is `077e22f19c0876ef3defc9895032542d0bb9b023ed16f4cbdeade122e5127abc`. The replay uses the same implementation and environment. It is not an independent implementation or a separate confirmation experiment.
