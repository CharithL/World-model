# HCWM 3.25 execution record

On 15 December 2026 the [code and plan](https://github.com/CharithL/World-model/commit/8fe3d0ea94fb8bc54ac4a8f99116c62db91d9082) were verified on hcwm-23 before compilation. The simulation and regressions used 32,768 training and 65,536 evaluation episodes. The [first outputs](https://github.com/CharithL/World-model/commit/80e1f4ff82080212655197abf0972c0c6ccf4090) were committed before replay. A four-worker run and a three-worker replay matched the three tables, model archive and checksum manifest byte for byte. All input checks and same-observation controls passed. No post-run changes to the experiment. The repeat does not add independent evidence.

Reproduce from experiments/HCWM_32_314 in a clean checkout.

```bash
JOBS=3 bash study325/run.sh study325/replay
(cd study325/replay && sha256sum -c ../results/outputs.sha256)
```
