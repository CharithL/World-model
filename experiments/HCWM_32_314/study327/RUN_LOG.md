# HCWM 3.27 execution record

The [source and plan](https://github.com/CharithL/World-model/commit/8922664731c307871171cffb7e6a526a2a999bd3) were verified before compilation on 15 December 2026. The [first run](https://github.com/CharithL/World-model/commit/7dc263347be66c23e9ec4d2bd83233007c09e0da) used four workers. After the outputs were verified on the branch, three workers reproduced them in a new directory. Five result tables, populations.zip and the manifest matched byte for byte.

From experiments/HCWM_32_314 use a new output path.

```bash
JOBS=3 bash study327/run.sh study327/replay
(cd study327/replay && sha256sum -c ../results/outputs.sha256)
```

In populations.zip the coordinate scale is in scale.npy. Each seed file contains the matched initial weights, the generation-by-memory-by-selection-by-genome fitness array, final populations and chosen weights. Memory order is original, records. Selection order is ordinary, placebo, targeted. The unselected baseline uses column zero of the initial population. The fixed rule and known-route references are repeated across seed columns for paired comparison. They add no independent replications.
