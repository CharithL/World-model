# Execution record

## First attempt, dd377ff6eb0ee0f45169d0e25f6cd8af715921b8

Pushed and verified the nine study files, simulator and matched generator on GitHub before execution. Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, g++ 14.2.0. Input hashes and gradient checks passed. Five workers completed their first supervised fit and stopped before evaluation. The training trace collector was a list indexed by arm name, causing a TypeError. No result or checkpoint was saved.

Correction before retry: initialize the trace collector as a dictionary. Preserve the protocol, generators, models, seeds, update budgets and criteria. Publish and verify before restarting all replicates.

## Second attempt, dc8c045b614a73bbf28161d7eeab32a961774824

Verified all files before restarting. All 32 replicates finished. Aggregation then stopped at the first checkpoint lookup. The CSV reader interpreted the literal world name "null" as missing. Examination of the output identifiers confirmed one empty world per seed. The intermediate CSVs and empty zip are excluded from publication.

Correction before retry: parse only empty fields as missing and require the complete world set during collection. No change to simulation, learning, routing, evaluation, sample size, or thresholds. Publish and verify first. Start a complete run from scratch. A separate three-worker replay already running the identical simulation and training code can use the verified CSV fix before aggregation.

## Completed run, f243cfe715896c7ad8cba05211281027a7545a43

Published and verified the reader correction before restarting. The five-worker run started from seed 0 and completed all 32 seeds. Each seed required 11 distinct fits, giving 352 fits in the full run. All gradient, simulator comparison and archive integrity checks passed. Both panels passed all 26 criteria each.

A separate three-worker replay used a second copy of the source fetched from GitHub. Simulation and training started at dc8c045. The only subsequent program change was to report.py, updated to f243cfe before the replay invoked it. All seven CSV files, all 16 checkpoint archives and the checksum manifest were byte-identical across the two completed runs. The three intermediate tables from the second attempt also matched the completed tables after restoring the missing world name. No thresholds or sample sizes changed.

This verifies reproducibility in one environment with different worker counts. The replay uses the same code and seeds and contributes no extra statistical observations.

## Published replay and fresh lives, 15 December 2026

After publication of [the results and checkpoints](https://github.com/CharithL/World-model/commit/b61bd5c7ee027beab1e1bbd9e5076220e29d57c9), verified all 29 files in that commit plus the original source, protocol and simulator inputs against GitHub. Ran `JOBS=7 bash run.sh reproduction` from a separate verified copy. All 352 fits finished and all 52 checks passed. The seven CSVs, 16 archives and checksum manifest matched the published originals byte for byte.

Published and verified the [supplemental simulation](https://github.com/CharithL/World-model/commit/8207da5c7ae54cdc469abb7369ecce4832585867) before execution. Reused the 32 saved network sets on independent scene streams. Five workers produced the [new results](fresh/README.md) and a second run with three workers reproduced all four CSVs and the checksum manifest exactly. These measurements remain separate from the original confirmation panel.

## Frequency-adjusted validation and deployment, 15 December 2026

Verified the attached report and reproduced the four fresh simulation tables exactly from ba78992. Published and checked [the adjusted plan and code](https://github.com/CharithL/World-model/commit/e98617f5e1b5c8296528d5ee3cbc25205a54b9d5) before execution. New scene streams and all 32 core checkpoints produced 96 refits. Two runs with five and three workers matched all four output hashes. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and g++ 14.2.0. The [primary survival contrast](adjusted/README.md) missed its criterion. No redefinition of the signal or threshold followed.
