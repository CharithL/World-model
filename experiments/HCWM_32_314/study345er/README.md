# Reproduce E-R after correction

See the [amendment and original protocol](PLAN.md), [workflow](../WORKFLOW.md), [restart notes](../CONTINUE.md) and [unchanged historical archive](https://github.com/CharithL/World-model/tree/df86146ba2144fd4d8e041a1cb5698f186a6a8b8/experiments/HCWM_32_314/study345er). Python 3.12, standard library and GNU sha256sum suffice. Use a fresh output path from this directory. Preserve any existing archives.

1. Verify the source commit, file contents and input manifest on GitHub before running any code.
2. Use `set -euo pipefail`, then `bash run.sh "$PWD/first" 2>&1 | tee first.log`. This verifies input hashes, runs regression checks, enumerates the population and verifies output hashes.
3. Publish the complete first directory and log under `results/` and `results.log`, including any failures. Verify the remote head and all bytes before running a separate replay.
4. Run `bash run.sh "$PWD/second" 2>&1 | tee second.log`. Compare `diff -qr first second`, `cmp first.log second.log` and `(cd second && sha256sum -c ../first/manifest.sha256)`. Archive both sets on mismatch. Identical files share the first manifest. Record the replay and interpretation before proceeding.

The original .25 hypothesis for check 5 remains scored in `original_criteria.csv`. The corrected equality, .50, belongs to the retrospective audit only.
