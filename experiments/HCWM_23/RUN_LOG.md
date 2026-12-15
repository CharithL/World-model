# Execution record

## First attempt, dd377ff6eb0ee0f45169d0e25f6cd8af715921b8

Pushed and verified the nine study files, simulator and matched generator on GitHub before execution. Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, g++ 14.2.0. Input hashes and gradient checks passed. Five workers completed their first supervised fit and stopped before evaluation. The training trace collector was a list indexed by arm name, causing a TypeError. No result or checkpoint was saved.

Correction before retry: initialize the trace collector as a dictionary. Preserve the protocol, generators, models, seeds, update budgets and criteria. Publish and verify before restarting all replicates.
