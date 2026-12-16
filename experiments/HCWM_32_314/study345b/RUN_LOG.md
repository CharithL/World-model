# HCWM 3.45B v2 | Publication, execution and replay

Branch hcwm-23, 16 December 2026. [Plan](PLAN.md) · [Data guide](DATA.md) · [Commands](RESTART.md) · [Findings](README.md)

| Checkpoint | Commit | Verification before proceeding |
|---|---|---|
| Plan and executable sources | [3d37d22f](https://github.com/CharithL/World-model/commit/3d37d22fbbdc62a4436b9eb8570c997477d71517) | Remote head and all 10 updated files matched. The four inherited inputs matched the 3.45A repository. |
| Pilot complete | [a182b585](https://github.com/CharithL/World-model/commit/a182b58522d72d9e7ddf3c79f03db85ba2a77bc9) | Remote head and 19 files matched, including the frozen calibration cutoff. |
| Failed development export and correction | [a00635eb](https://github.com/CharithL/World-model/commit/a00635eb0e6192dc9dd32e07322c51a26d8f9ed0) | Verified all 12 files before the retry in a fresh directory. |
| Selection lock | [3d78ed14](https://github.com/CharithL/World-model/commit/3d78ed14f30b98d5e514ddb937b8627d50a7304b) | Verified head and all 14 files before the first confirmation batch. |

## Why there are two source manifests

Run the pilot at 3d37d22f. Use a00635eb or the subsequent selection commit for development and confirmation. The only executable difference is the name of an output column in the development report. Reproducing the pilot with the newer manifest will change its input ledger and the hash covering that ledger. Preserve the exact version for byte comparison.

The first development export stopped on duplicate keyword Cstar after writing all 768 lives and before selecting any configuration. The six [failed-attempt data files](failures/dev01/README.md) and the raw hashes matched the retry exactly. Those samples count once. No scientific rule, stream, sample size or estimation code changed. The pilot and development streams use separate phase identifiers.

The selected indices are 2, 4, 2, 5, 0 and 4. L1 uses 16 batches, L2 800 visits, L3 200 visits, L4 eight batches and λ = 6, and independent L5 uses 0.65 times the pilot cutoff. L6 uses the pilot cutoff plus 1.5 and retrieval threshold 5. It passed the development control screen. The lock's SHA-256 is 67abb5f2d95813c2209e1f39573f230609df5ce253587004053b79f0106e2d38. The dev table was closed before confirmation.

Use Linux x86-64, GCC 14.2, the pinned NumPy, pandas and SciPy versions and XZ 5.8.1. Each stage checked source and input hashes before compilation. The first run used eight OpenMP workers. For a fresh replay we fetched the original pilot sources and inputs directly by commit, verified each Git blob, then fetched and checked the corrected scorer and source manifest for subsequent phases. Replays use seven workers and a separate output directory. See the timings in [logs](logs).

## Confirmation

[Published outputs a5511ae9](https://github.com/CharithL/World-model/commit/a5511ae93a3ebcc9b4df4fd48379773e250d301b). Verified all 38 files and head before starting confirmation replay. The 108 simulation batches took a summed 60.20 seconds on the first confirmation run. This includes stream generation, online updates, fork copies and serialization into memory. Compilation, extra file handling, statistics, publication and verification are outside those batch times. The clocks do not compare model reasoning speeds or equal workloads across implementations.

### Reproduce from a checkout with the history available

The following restores the original sources for each stage using a separate worktree. First verify the source and result commits against the published record. Run from repository root with Python dependencies already installed. Use an unused output directory. No push is needed to repeat the identical published code.

```bash
set -eu
dest=$(mktemp -d)
repo=$(pwd)
study=experiments/HCWM_32_314/study345b
git worktree add --detach "$dest/initial" 3d37d22fbbdc62a4436b9eb8570c997477d71517
git worktree add --detach "$dest/locked" 3d78ed14f30b98d5e514ddb937b8627d50a7304b
bash "$dest/initial/$study/run.sh" pilot "$dest/pilot" 7
bash "$dest/locked/$study/run.sh" dev "$dest/dev" 7 "$dest/pilot/cut.txt"
cmp "$dest/dev/lock.txt" "$repo/$study/dev/lock.txt"
bash "$dest/locked/$study/run.sh" confirm "$dest/confirm" 7 "$dest/dev/lock.txt"
for stage in pilot dev confirm; do
    cmp "$repo/$study/$stage/manifest.sha256" "$dest/$stage/manifest.sha256"
    (cd "$dest/$stage" && sha256sum -c manifest.sha256 && sha256sum -c raw.sha256)
done
```


## Reproducibility decision

All 65 deterministic manifest entries and three manifests matched byte for byte. Independently checked all raw batch hashes and compared the two sets of 132 raw batches directly. The seven-worker confirmation replay took a summed 61.40 seconds in the engine. Timing logs are preserved separately. No additional statistical samples are credited to replay. All stages are complete and no study is running.

| Stage | Manifest entries | Raw batches | Manifest SHA-256 |
|---|---:|---:|---|
| Pilot | 17 | 18 | 396b73379d77c74c566cf60f381a9bb5ca02e4e04142f36237a6b8aa4d784d68 |
| Development | 12 | 6 | a5c05d5816f5293d82b8295f26901495b124ca23f8ec710a5180510ef77516bc |
| Confirmation | 36 | 108 | b5a190e05b9cd2a5eb8383c5e47bfca36b0f03f2c0a502b03181e9316aad0dac |

The published output checkpoint includes all six scientific failures. The sole execution failure was the development table naming conflict preserved above. Stop here for review.
