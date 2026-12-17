# HCWM 3.45E-K | Reproduction record

[Verified source](https://github.com/CharithL/World-model/commit/540ea7a325165c7ed9f59103e32e7851361f7f30) · [Verified first outputs](https://github.com/CharithL/World-model/commit/4dddccac4b814bd3cd73bf991d4a33ece8ff3dd7) · [Comparison](compare.log) · [First log](results.log) · [Replay log](replay.log)

Python 3.12.16 and NumPy 2.3.5. Both runs exhaust the finite design with a single BLAS thread. All four CSV files, fitted reader weights, the manifest and log reproduced byte for byte.

The first archive was verified against GitHub before replay in a separate fresh directory. The recursive byte comparison, log comparison and SHA-256 checks all passed. Identical replay outputs are represented by [the shared manifest](results/manifest.sha256). This checks reproducibility on the same inputs. A fresh confirmation is a separate question.
