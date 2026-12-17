# HCWM 3.45E-A | Publication, first run and replay

**16 December 2026 · verified**  
[Scientific report](RESULTS.md) · [Exact design](PLAN.md) · [Criteria](results/gates.csv) · [Output hashes](results/manifest.sha256) · [Runner](README.md)

1. Started on hcwm-23 at [a863f98](https://github.com/CharithL/World-model/commit/a863f987e0ddfa5f5594f95324a649bfc1c563c3). The requested scope was mathematical feasibility and shortcut analysis only.
2. Published [19c424b437504123a81bdc8c7003b0ed7c6b16cc](https://github.com/CharithL/World-model/commit/19c424b437504123a81bdc8c7003b0ed7c6b16cc) before the first execution. Verified the branch head, all six input files and the source manifest against GitHub. The first run used CPython 3.12.16 on Linux x86-64, standard library only, with hash seed 0. It completed in 0.547 seconds. [First log](first.log)
3. Published [a5954fa18a4cd990895692c295d6ba66e5c2c3ad](https://github.com/CharithL/World-model/commit/a5954fa18a4cd990895692c295d6ba66e5c2c3ad) with the full output, including every failed specificity check. Verified that the branch matched the frozen inputs, all 14 result files and the manifest before replay.
4. Ran a new Python process in an unused output directory with hash seed 731. It completed in 0.532 seconds. Both sets passed their own SHA-256 checks, and the runner compared every file and the manifests byte for byte. [Replay](replay.log) · [Comparison](compare.log)

The output manifest has the same SHA-256 in both directories.

```text
4ab2fbc34d7b70ceba031fd27cbb43de325d1606b2154617f1ff02958e5f0f50
```

This is exact enumeration with no stochastic trials. Python's hash seed affects hashing and supplies no scientific variation. The numerical checks include agreement of a factorized solver with exhaustive action maximization and agreement of a combinatorial bound with exhaustive codebook search. Repeating the same software checks reproducibility and cannot independently validate the scientific interpretation.

## Reproduce with archived reference

Run in a new checkout using the results commit. This commit preserves the identical published source plus all reference files.

```bash
set -euo pipefail
sha=a5954fa18a4cd990895692c295d6ba66e5c2c3ad
git clone --single-branch --branch hcwm-23 https://github.com/CharithL/World-model.git world-ea-verify
cd world-ea-verify
git merge-base --is-ancestor "$sha" origin/hcwm-23
git checkout --detach "$sha"
test "$(git rev-parse HEAD)" = "$sha"
cd experiments/HCWM_32_314/study345ea
sha256sum -c sources.sha256
(cd results && sha256sum -c manifest.sha256)
work=$(mktemp -d)
bash run.sh run "$work/replay" 731
bash run.sh compare "$PWD/results" "$work/replay"
```

The analysis is complete. Do not interpret the STOP_LEVEL8_CLAIM decision as failure of a trained agent. The experiment identifies alternative solutions and the limits of the test. No agent was trained.
