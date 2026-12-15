# HCWM 3.22 execution record

On 15 December 2026 the [protocol and executable sources](https://github.com/CharithL/World-model/commit/f20917c389e56d1129157fb09b614ec9b074c405) were published on hcwm-23 and verified against the local Git tree and individual file hashes. Four workers generated the first run. All identity checks passed. The first replay preparation omitted the required 2.6–3.1 archive and stopped at input verification before simulation. Restoring that archive in the replay directory allowed a three-worker replay. The three CSV files and checkpoint ZIP matched the first run exactly. Same machine, same seeds, no independent statistical sample and no program changes.

Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++ 14.2.0 with native CPU flags. The run missed two reliability criteria and the count comparison. The plan was retained.
