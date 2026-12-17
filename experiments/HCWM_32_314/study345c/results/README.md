# HCWM 3.45C | Independent results and run record

**27 passed · 8 failed · 0 inconclusive**  
The complete natural and controlled panels ran on 16 December 2026 with eight workers. The process exited successfully. Full scientific acceptance failed.

[Report](HCWM-3.45C/HCWM-3.45C-report.md) · [35 decisions](HCWM-3.45C/output/tests.csv) · [Six groups](HCWM-3.45C/output/groups.csv) · [Logs](HCWM-3.45C/logs/) · [Audit](HCWM-3.45C/audit/) · [Complete ZIP](HCWM-3.45C-independent.zip) · [Checksums](HCWM-3.45C-delivery.sha256)

## Outcome

The run covered 13,824 natural lives and 2,048 independent controlled futures. Each controlled future was shared across 16 paired conditions. L7 met the sustained repair criterion in 136 of 182 initially wrong C★ lives and 61 of 145 initially wrong T2 lives. Its action success exceeded locked membership in both cohorts. Fresh refit also repaired these errors. The results support limited structural correction in a supplied two-table learner. They leave independent Level 9 unresolved.

| Group | Passed | Failed IDs |
|---|---:|---|
| Natural | 7 / 8 | 8 |
| Controlled | 4 / 8 | 13, 14, 15, 16 |
| Causal | 3 / 4 | 19 |
| Utility | 3 / 4 | 22 |
| Benchmarks | 4 / 5 | 28 |
| Protection | 6 / 6 | None |

All failures occurred in T2. The [independent calculation](HCWM-3.45C/audit/independent_tests.csv) agrees on every decision. The [first-edit diagnostics](HCWM-3.45C/audit/first_by_target.csv) and other secondary decompositions are exploratory. The [original handoff](../README.md) and the report document the circumstances of the first run, before publication.

## Provenance

- [Source commit](https://github.com/CharithL/World-model/commit/dc95691bce2627cc1838ed3f71ae4bb0f005e8c2) on `hcwm-23` with the [published protocol](../PLAN.md), [input hashes](../sources.sha256) and frozen 3.45B lock.
- [Run log](HCWM-3.45C/logs/run.log), [environment](HCWM-3.45C/logs/environment.log), [checks](HCWM-3.45C/output/checks.txt), [manifest](HCWM-3.45C/output/manifest.sha256) and [raw batch hashes](HCWM-3.45C/output/raw.sha256).
- Output manifest SHA-256 `603bfd7ae47797657b33c7af33117c233f316cd3aaae2f177411e095dfd38f53`
- Archive SHA-256 `f7adfb2bf52d1ac49e24293b942bf7b2a5e9c9ad96a20d9681999e51e9532ecb`

## Verify the saved run

The tables, report, logs and independent analyses are browsable here. The ZIP holds all 414 files, including the 124 original lifetime CSVs, their checksum sidecars and the lossless compressed copies. Run from this results directory. The extraction uses a new temporary directory so it leaves the checkout untouched.

```bash
set -euo pipefail
sha256sum -c HCWM-3.45C-delivery.sha256
work=$(mktemp -d)
unzip -q HCWM-3.45C-independent.zip -d "$work"
(cd "$work/HCWM-3.45C" && sha256sum -c SHA256SUMS)
first="$work/HCWM-3.45C/output"
(cd "$first" && sha256sum -c manifest.sha256 && sha256sum -c raw.sha256)
```

## Next checkpoint

No second production run is included. A separate replay would use the exact source commit in a fresh checkout and the environment in the [handoff](../README.md). From that checkout's study345c directory, in the same shell as the verification commands, use the following commands. Preserve both outputs and logs if they differ. A replay checks determinism and adds no independent lives.

```bash
sha256sum -c sources.sha256
bash run.sh run "$work/replay" 7 2>&1 | tee "$work/replay.log"
bash run.sh compare "$first" "$work/replay"
```
