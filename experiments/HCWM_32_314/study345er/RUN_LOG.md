# HCWM 3.45E-R | Corrected reproduction record

[Prior version](https://github.com/CharithL/World-model/tree/df86146ba2144fd4d8e041a1cb5698f186a6a8b8/experiments/HCWM_32_314/study345er) · [Corrected source](https://github.com/CharithL/World-model/commit/76356f5db2c1e6a200dc01831b5177132e7e5727) · [First corrected outputs](https://github.com/CharithL/World-model/commit/98a993869060d7b91ec7576b16b9b7a88b1f4536) · [Inputs](sources.sha256) · [Outputs](results/manifest.sha256) · [First log](results.log) · [Replay log](replay.log) · [Comparison](compare.log)

1. Verified the branch head and all ten published source and documentation files against local contents before executing anything. Checked the E-Q provenance. Preserved the original outputs separately.
2. Ran Python 3.12.16 via `bash run.sh "$PWD/results" 2>&1 | tee results.log` with pipefail enabled. All nine regression assertions passed, including the one-duplicate negative test for all four ceilings. The exhaustive run failed original check 5 and passed the post hoc .50 equality.
3. Published and verified the head and all eleven first-archive paths, including the unchanged enumeration and the failed original criterion, before replay. Rechecked executable sources, input hash list and branch head.
4. Used `bash run.sh "$PWD/replay" 2>&1 | tee replay.log` in a fresh output directory. Both runs verified the input and output manifests. The first manifest also validated every replay CSV. Recursive directory comparison, manifest comparison and log comparison found no differences. The first archive stores the shared files.

Both manifest hashes are `63e0fa8785d3c2fc399ce986748a59d25e6f7f4051fa451273670a8764cd5204`. Both log hashes are `f6568e7876f838b84ae15275124d19c805ce6394164b73344f815506b5276ffe`. This was a deterministic replay with no training or fresh confirmation.
