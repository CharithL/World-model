# HCWM 3.23 execution record

On 15 December 2026 the [design and code](https://github.com/CharithL/World-model/commit/d73fbe91e41558f78f82d57eedd27618f712402f) were published and verified on hcwm-23 before execution. Four workers ran the protocol. Three workers ran the same protocol in a second directory. All three result tables and the model archive were byte-identical. This replay adds no independent observations. The seven reliability bounds passed, as did the direct comparison. The simple match-count comparison failed. No parameters or criteria were changed after the run.

Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and g++ 14.2.0 with native CPU optimizations.
