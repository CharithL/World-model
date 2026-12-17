# E-X | 17 December 2026

[Source](https://github.com/CharithL/World-model/commit/b72df1b81466077e2d9a7172d06f7f2c243aa5fb) verified on hcwm-23 with six changed paths plus 52 E-W input paths before first execution. [First archive](https://github.com/CharithL/World-model/commit/f538f1fd193fbc48ccc1996180245c35acb668d6) verified at the live head. A preliminary source comparison incorrectly paired E-X remote paths with E-W local files and flagged run.sh. Before any replay, verified all nine E-X source and archive paths directly against the correct local directory in addition to the 52 verified E-W paths. No source change or experimental retry.

Python 3.12.16, NumPy 2.3.5, [commands](README.md) with fresh ../xreplay. Both executions exited 0. All 32 frozen fits passed reference checks. [Manifest](results/manifest.sha256), both entries and logs identical. [Comparison and hashes](comparison.txt) · [First log](results.log) · [Replay](replay.log). No new fits or fresh evidence from replay.
