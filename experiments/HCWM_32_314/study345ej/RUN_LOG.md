# HCWM 3.45E-J | Reproduction record

[Verified source](https://github.com/CharithL/World-model/commit/9dd9c5f65fafac2760e08440dd7d82f7ccb3569a) · [Verified first outputs](https://github.com/CharithL/World-model/commit/b691a766a4b2e7327578743f30bc7b91c0a7eba0) · [Comparison](compare.log) · [First log](results.log) · [Replay log](replay.log)

First source [e3a4747ca1c1ea2bdb1de33cb7774666b070b4fa](https://github.com/CharithL/World-model/commit/e3a4747ca1c1ea2bdb1de33cb7774666b070b4fa) failed during table indexing after the gradient and E-I checks. [Original exception](failed-attempt.log). No per-seed outputs were written. The corrected run used five workers and the replay used two. Both used Python 3.12.16 and NumPy 2.3.5 with single-threaded BLAS. All 22 CSV files, including 16 sets of parameters, reproduced exactly.

The first archive was verified against GitHub before replay in a separate fresh directory. The recursive byte comparison, log comparison and SHA-256 checks all passed. Identical replay outputs are represented by [the shared manifest](results/manifest.sha256). This checks reproducibility on the same inputs. A fresh confirmation is a separate question.
