# HCWM 3.45E-C | Reproduction record

1. [8aeb5cbb2031017570cebbd6257a56e927d9486c](https://github.com/CharithL/World-model/commit/8aeb5cbb2031017570cebbd6257a56e927d9486c) was on hcwm-23 before execution. The nine changed files and five reused sources matched the branch copy. Commands and pinned versions are in the [run guide](README.md).
2. The [first batch](first.log) completed 32 seeds and checked every output hash. The outer job tracker tried to save a session ID after the command had already finished and raised a bookkeeping error. We checked the retained log and independently rechecked all 37 file hashes. No change to executable files and no replacement run.
3. [c9c33b29e4001b1266c40cf2ec0376d7d8f7250a](https://github.com/CharithL/World-model/commit/c9c33b29e4001b1266c40cf2ec0376d7d8f7250a) archives those outcomes. All 41 changed files were read back, the branch head matched and both sets of source files and the output manifest were checked before replay.
4. A [fresh directory replay](replay.log) matched all 37 data files, the manifest and console log byte for byte. [Comparison](compare.log) · [Reload](reload.log). Reloading the parameters reproduced all 3,136 policy measurements. These are computational checks using the same implementation. Independent replication remains separate.

Manifest SHA-256 is `120f6dd2984dcbf418ea78a9a14c46719ce4d53bdac1e50f350be0e77162e8ed`.

No job remains active for this study. Use the output checkpoint above to reproduce or reuse the saved parameters. [Findings](RESULTS.md)
