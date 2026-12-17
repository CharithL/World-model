# HCWM 3.45E-H | Execution and replay record

1. [`1e1719f`](https://github.com/CharithL/World-model/commit/1e1719fcc9f376b5146a594b52d87ef1eb99c605) froze the model, grid, qualification rule, source hashes and ten checks. Every source byte and the branch update were verified before execution.
2. The deterministic first run completed all 20 hazard-price cells using Python 3.12. No source changed, no cell was excluded and no threshold was modified.
3. [`6de9202`](https://github.com/CharithL/World-model/commit/6de92020941b31e7e503988881bc96377a2cf0dc) archived and verified the full grid, decisions, manifest and first log before replay.
4. A fresh-directory replay reproduced all four result files, the manifest and console log byte for byte. See [comparison](compare.log).

The manifest-file SHA-256 is `d9d64a1682172888f99a953027e538f7f372b8d852cb6c5d406bfd6b6975b5bf`. This replay checks deterministic execution of the same implementation. It is not an independent implementation or a separate confirmation experiment.
