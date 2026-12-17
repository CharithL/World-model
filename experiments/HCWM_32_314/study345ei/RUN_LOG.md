# HCWM 3.45E-I | Execution and replay record

1. [`2644980`](https://github.com/CharithL/World-model/commit/26449802c3029839fc98fa139f55e94a4e6b6498) froze the delayed-feedback model, grid, source hashes, thresholds and twelve checks. Every source byte was verified on the branch before execution.
2. The deterministic first run completed all 20 hazard-price cells using Python 3.12. No source, cell, comparator or threshold changed.
3. [`f045f63`](https://github.com/CharithL/World-model/commit/f045f6392f409339c7e1dc25b2c74efb68cf292c) archived and verified all first outputs and the console log before replay.
4. A separate fresh-directory replay reproduced all result files, the manifest and console log byte for byte. See [comparison](compare.log).

The manifest-file SHA-256 is `a9064de4f9a78b39943b7c053045e425eec976a5449ac06d28ba36690d080216`. The replay checks deterministic execution of one implementation. It is not an independent implementation or a confirmation experiment.
