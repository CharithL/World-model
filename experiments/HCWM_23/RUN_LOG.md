# Execution record

## First attempt, dd377ff6eb0ee0f45169d0e25f6cd8af715921b8

Pushed and verified the nine study files, simulator and matched generator on GitHub before execution. Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, g++ 14.2.0. Input hashes and gradient checks passed. Five workers completed their first supervised fit and stopped before evaluation. The training trace collector was a list indexed by arm name, causing a TypeError. No result or checkpoint was saved.

Correction before retry: initialize the trace collector as a dictionary. Preserve the protocol, generators, models, seeds, update budgets and criteria. Publish and verify before restarting all replicates.

## Second attempt, dc8c045b614a73bbf28161d7eeab32a961774824

Verified all files before restarting. All 32 replicates finished. Aggregation then stopped at the first checkpoint lookup. The CSV reader interpreted the literal world name "null" as missing. Examination of the output identifiers confirmed one empty world per seed. The intermediate CSVs and empty zip are excluded from publication.

Correction before retry: parse only empty fields as missing and require the complete world set during collection. No change to simulation, learning, routing, evaluation, sample size, or thresholds. Publish and verify first. Start a complete run from scratch. A separate three-worker replay already running the identical simulation and training code can use the verified CSV fix before aggregation.
