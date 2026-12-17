# E-T execution and reproduction · 17 December 2026

- [E-S replay and findings](https://github.com/CharithL/World-model/commit/d1360caf5ca2a0b155db76ad7f85d2e6978a596f)
- [E-T source](https://github.com/CharithL/World-model/commit/473613b68526f14a5d5773fa6c3b4cc4bc224124) with [plan](PLAN.md) and [hashes](sources.sha256). Source manifest SHA-256 `4215b0518f36d5d3c8da870c396e87b195cb0d267957c4e1919e75500e65832b`.
- [First results](https://github.com/CharithL/World-model/commit/16c67d6e66cc0f459102595f6eb566916277ca34) with [first log](results.log), [manifest](results/manifest.sha256), [operators](results/operators.json) and [per-seed checkpoints](results/).
- Python 3.12.16, NumPy 2.3.5. Four workers first, two for replay. No network fitting. All reference metrics agreed with E-S. Both processes exited normally.
- Verified 57 GitHub paths at the source head before the first execution. Published and verified 41 changed paths for the first archive. Rechecked 97 distinct paths against the GitHub archive commit before replay, including E-S inputs and E-T outputs. Both run scripts also verified all chained input manifests.
- [Replay log](replay.log) and [comparison](comparison.txt). Both directories matched byte for byte including all 38 manifest entries and the manifest. Logs also matched. Store the common files once. No independent confirmation from replay.
- Both output manifests SHA-256 `f79f542bc8812eb519b44afbad259ed8310a606891a5aa7fa9f5087359acd171`
- Both logs SHA-256 `9dd9c94665eb489021c34788bb753968cb370dc9f82113eb6077d81d8a324de5`

Recheck from the repository root on hcwm-23 with the published files.

```bash
set -euo pipefail
cd experiments/HCWM_32_314/study345et
sha256sum -c sources.sha256
(cd results && sha256sum -c manifest.sha256)
work=$(mktemp -d)
JOBS=2 bash run.sh "$work/replay" 2>&1 | tee "$work/replay.log"
diff -qr results "$work/replay"
cmp results.log "$work/replay.log"
first="$PWD/results"
(cd "$work/replay" && sha256sum -c "$first/manifest.sha256")
```

[Findings](RESULTS.md) · [Next checkpoint](NEXT.md)
