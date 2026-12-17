# HCWM 3.45D | Full replay verified

**16 December 2026 · 11 passes, 17 failures, zero inconclusive.** All 40 output manifest entries and the manifest itself matched byte for byte. The 32 raw CSV batches also matched the original eight-worker output byte for byte. The six-worker execution took 84.382 seconds.

[Findings](RESULTS.md) · [28 decisions](results/tests.csv) · [Groups](results/groups.csv) · [Protocol](PLAN.md) · [Replay log](replay/run.log) · [Comparison log](replay/compare.log) · [Raw file comparison](replay/raw-compare.txt) · [Manifest](results/manifest.sha256)

Manifest SHA-256 for both runs

```text
968535d230f2ec920f220920cce829f36f814c877f6d93b8c0d9349625edfbc5
```

The replay confirms numerical reproducibility with identical seeds. The scientific sample remains 1,024 independent lineages. The average advantage of own versus exchanged history depended on the deliberately impaired reviewer. The intact learner failed to demonstrate an advantage over fresh validation alone. No group passed all its tests, and independent reflective self-modelling remains unresolved.

## Provenance

- The [initial simulation](https://github.com/CharithL/World-model/commit/fc178a1a293f61a107f2f345807e2372c7274721) used eight workers. All raw batches were generated before the [first scoring check failed](attempt1/run.log).
- The [scoring correction](https://github.com/CharithL/World-model/commit/34c7b648846a9343a64888f8147f922d0e41aac0) reconciled the check with the registered 128-batch follow-up. The new scorer kept every raw file, threshold and statistical comparison. The 12 other inputs besides the scorer and manifest were identical. The two input digests are preserved in [attempt1](attempt1/input.sha256) and [results](results/input.sha256).
- The [first results checkpoint](https://github.com/CharithL/World-model/commit/0df21a6f899fd7b094a831d24fa7655cad2eeeae) contains both the corrected code and the complete reference output. Before replay the branch head, 32 archived records, text files and frozen inputs were verified against GitHub.
- The replay used a fresh output directory and a newly compiled executable with six workers. The runner regenerated every practice world, natural assessment, probe and decision. The published raw records were used only for comparison. Linux x86-64, GCC 14.2.0, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and liblzma 5.8.1.

## Reproduce from the results checkpoint

For both the source and the archived reference in one checkout, use the following with GCC, OpenMP, Python 3.12 and Git installed. Use an unused checkout path. The archive stores 32 lossless XZ files, with 16 history batches and 16 evaluation batches. The comparison includes the corrected input digest, synthetic checks, raw digest list, five tables and the 32 compressed records. The executable and wall times are outside the manifest.

```bash
set -euo pipefail
sha=0df21a6f899fd7b094a831d24fa7655cad2eeeae
git clone --single-branch --branch hcwm-23 https://github.com/CharithL/World-model.git world-345d-replay
cd world-345d-replay
git merge-base --is-ancestor "$sha" origin/hcwm-23
git checkout --detach "$sha"
test "$(git rev-parse HEAD)" = "$sha"
cd experiments/HCWM_32_314/study345d
sha256sum -c sources.sha256
(cd results && sha256sum -c manifest.sha256)
work=$(mktemp -d)
python3 -m venv "$work/venv"
source "$work/venv/bin/activate"
python3 -m pip install -r ../requirements.txt
bash run.sh run "$work/replay" 6
bash run.sh compare "$PWD/results" "$work/replay"
```

For a quick check of the statistical analysis alone, run `bash run.sh rescore "$PWD/results" "$work/rescore"` in the same setup. Reserve an unused destination. If any output differs, preserve both sets, compiler and dependency versions, logs and hashes for investigation.
