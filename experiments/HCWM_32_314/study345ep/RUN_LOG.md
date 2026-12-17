# HCWM 3.45E-P | Reproduction record

[Verified source](https://github.com/CharithL/World-model/commit/bfe073c6faec867ede0c2c30cc8b02e383b775bb) · [Verified first outputs](https://github.com/CharithL/World-model/commit/63ca2986e9e3aec23fc864912f1d82279eea6db4) · [Comparison](compare.log) · [First log](results.log) · [Replay log](replay.log)

Python 3.12.16 and NumPy 2.3.5. Both single-threaded sweeps restored the 16 archived E-O networks. All input hashes were checked before and after each sweep. All five CSV files and both logs reproduced exactly.

The first archive was verified against GitHub before replay in a separate fresh directory. The recursive byte comparison, log comparison and SHA-256 checks all passed. Identical replay outputs are represented by [the shared manifest](results/manifest.sha256). This checks reproducibility on the same inputs. A fresh confirmation is a separate question.
