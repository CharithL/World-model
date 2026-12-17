# E-S replay record · 17 December 2026

- Source [44d1a7b](https://github.com/CharithL/World-model/commit/44d1a7bbee450fc7d8fb44b1129962b05037ce8f). [First archive](https://github.com/CharithL/World-model/commit/28232bf4593dce066a0d24136d95f076515c10f4) on hcwm-23.
- After the handoff there was no published replay record and no active local job. This runner retrieved the archive at its exact SHA. All 42 original commit paths, the six source and provenance hashes, their manifest, and all 39 output hashes were verified. The input files matched the source commit.
- Python 3.12.16, NumPy 2.3.5. The first results were left untouched. A fresh two-worker replay followed [README](README.md) with the original 16 seeds. All gradient checks passed.
- [Comparison](comparison.txt) found identical output trees including the manifest, 16 parameter archives and 16 seed checkpoints. The [second log](replay.log) matches [the original](results.log) byte for byte. It was named second.log at comparison. Shared result bytes are retained once. Reproduction adds no independent cases.
- Manifest SHA-256 `4de68e3e982b2e1b881eef64673046fabbbe05e81355a583d35738457b7f8dac`
- Both logs SHA-256 `1155472bbd3d59f52b1718c243dfa878757f97baa239cc807a0fa0894bd59127`

```bash
set -euo pipefail
cd experiments/HCWM_32_314/study345es
sha256sum -c sources.sha256
(cd results && sha256sum -c manifest.sha256)
work=$(mktemp -d)
JOBS=2 bash run.sh "$work/second" 2>&1 | tee "$work/second.log"
diff -qr results "$work/second"
cmp results.log "$work/second.log"
first="$PWD/results"
(cd "$work/second" && sha256sum -c "$first/manifest.sha256")
```

Next step is the [frozen-state diagnostic](RESULTS.md). Do not retrain E-S or change its criteria.
