# HCWM 3.24 execution record

[Plan and runnable code](https://github.com/CharithL/World-model/commit/1d801842e97a829a0ad0c89d64f8592225bbcadd) published on hcwm-23 and verified before execution on 15 December 2026. Four workers generated the first run. Three workers reproduced the three CSV tables and the weight archive byte for byte in a separate directory. Both passed the same-input clone check. The replay reuses the same seeds. All twenty decision bounds are preserved including the ten failures.

Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and g++ 14.2.0. Native flags may affect numerical reproducibility on other CPUs.
