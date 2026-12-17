# HCWM 3.45E-M | Reproduction record

[Verified source](https://github.com/CharithL/World-model/commit/1607247e4fdedef97a0e83eb759041467fbd27ff) · [Verified first outputs](https://github.com/CharithL/World-model/commit/dff1fa069d0643bcb391f3fce49c1786c2fccf10) · [Comparison](compare.log) · [First log](results.log) · [Replay log](replay.log)

Python 3.12.16 and NumPy 2.3.5. Four workers first and two on replay. The 21 CSVs include pair scores, traces, network parameters, assignment splits, count tables, controls and decisions. The E-L module and E-L findings were checked as inputs. All 16 seeds completed both times.

The first archive was verified against GitHub before replay in a separate fresh directory. The recursive byte comparison, log comparison and SHA-256 checks all passed. Identical replay outputs are represented by [the shared manifest](results/manifest.sha256). This checks reproducibility on the same inputs. A fresh confirmation is a separate question.
