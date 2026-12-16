# HCWM 3.45C | Independent run handoff

**Source checkpoint for another runner. No 3.45C outcomes are claimed here.**

Can the agent use later errors to correct its own earlier choice of what to relearn? [Read the protocol first](PLAN.md). The [data guide](DATA.md) explains the output. The [predecessor](../study345b/README.md) had fixed membership after one promotion. This follow-up tests one-entry corrections on naturally mistaken commitments, controlled omissions and intrusions, and identical future streams with the first edit blocked or redirected. It retains the difficult T2 panel.

## 1. Fetch and verify the exact source

Repository [CharithL/World-model](https://github.com/CharithL/World-model), branch hcwm-23. Use the full 40-character source SHA supplied with the handoff. **Do not substitute the current tip.** This folder depends on sibling files in the same commit. Copying only this directory is insufficient.

Use Linux x86-64, GCC 14.2 with OpenMP, Python 3.12, XZ/liblzma 5.8.1 and the [pinned Python packages](../requirements.txt). There is no GPU, model download, API key or learned-weight dependency. In a fresh working directory set SHA to the handoff hash and run the following. Fetching the branch verifies the commit is published even if the branch later advances.

```bash
set -euo pipefail
: "${SHA:?Set SHA to the full 3.45C source commit}"
git clone --single-branch --branch hcwm-23 https://github.com/CharithL/World-model.git hcwm345c
cd hcwm345c
git fetch origin hcwm-23
git merge-base --is-ancestor "$SHA" origin/hcwm-23
git checkout --detach "$SHA"
test "$(git rev-parse HEAD)" = "$SHA"
test -z "$(git status --porcelain)"
cd experiments/HCWM_32_314/study345c
sha256sum -c sources.sha256
python3 -m venv /tmp/hcwm345c-venv
source /tmp/hcwm345c-venv/bin/activate
python -m pip install -r ../requirements.txt
```

The frozen lock and both parent C++ headers are part of the manifest. Do not regenerate the 3.45B development phase or change any setting. The one requested run contains all natural and controlled cases and all 35 tests. No new calibration of selection thresholds is needed.

## 2. Execute

Run this from the study folder in the verified checkout. Choose unused absolute paths on a writable disk. Save the shell output outside the output directory. The **run** command includes all checks. The optional **check** command runs the constructed checks alone.

```bash
set -euo pipefail
OUT=/tmp/hcwm345c-first
bash run.sh run "$OUT" 8 2>&1 | tee "$OUT.log"
cat "$OUT/groups.csv"
cat "$OUT/tests.csv"
sha256sum "$OUT/manifest.sha256"
```

The final argument is the number of workers. Four is fine on a smaller machine. For checks alone use `bash run.sh check`. No command in this study writes to GitHub. The runner must have separate authorization before publishing results.

A zero process exit status means the execution and file checks completed. Read the group and individual decisions even if the program exits normally. A failed or inconclusive scientific test is a valid outcome. Do not rerun to search for a pass.

## 3. Preserve, restart and replay

Use the [repository workflow](../WORKFLOW.md). Preserve the original commit, environment versions, log, all summaries, compressed records, input and raw hashes, checks and deterministic manifest. The compressed records contain every original CSV byte. The engine binary, redundant unpacked batches and per-batch checksum sidecars need not be committed. Keep the original output for comparison. If only reporting to the researcher, return the bundle and wait for verified publication before a separate replay.

For an interruption repeat the same command with the same output path and manifest. The runner verifies every completed 128-life batch before reuse. A completed directory is verified instead of run again. A failed integrity check or source error requires preserving the log and partial output. Do not change code or silently repair data in place. Publish and verify a corrected commit before any new execution in a new directory.

After first results are published and verified, repeat the source checkout in another directory with the same SHA. Use separate output paths and another worker count.

```bash
set -euo pipefail
bash run.sh run /tmp/hcwm345c-replay 7 2>&1 | tee /tmp/hcwm345c-replay.log
bash run.sh compare /tmp/hcwm345c-first /tmp/hcwm345c-replay
```

Retain both sets on a mismatch. Replaying identical lives adds no independent samples. The study ends after the registered report. Return the source SHA, manifest hash, worker counts, each group decision, failed and inconclusive IDs, cohort sizes, protected-control harms, first-edit effects and the C★ and T2 results. Separate natural from injected errors. Record any divergence from the specified environment.

## Source map

- [revision.hpp](revision.hpp) implements the evidence window, proposals, fresh validation and the four policies.
- [study.cpp](study.cpp) generates the natural and controlled streams, interventions, per-life metrics and constructed checks.
- [score.py](score.py) validates the samples and computes the locked tests and descriptive analyses.
- [run.sh](run.sh) performs verification, compilation, resumable execution, analysis and comparison.
- [sources.sha256](sources.sha256) freezes this source and its inherited dependencies.
