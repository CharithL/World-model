# HCWM 3.29 execution record

The [design and code](https://github.com/CharithL/World-model/commit/c6a42a7b2274c06c28fe389dea30f8faa02529bd) were published on 15 December 2026. The first branch read returned the previous revision. No execution occurred until a second read showed the new revision and all seven remote file hashes matched local files. No code changed. Four workers produced the [first results](https://github.com/CharithL/World-model/commit/79eb181856a8182d2d315ceb4b9818d54985f038) on 32,768 training and 65,536 test episodes. After the results commit, a three-worker replay matched all five CSV tables, the model ZIP and manifest exactly.

The finite-difference audit sampled the largest absolute gradient coordinate of each parameter array for each of two observation losses. All eighteen absolute errors were under 3.5e−11. Changing realized observations from step eight onward left predictions through step eight identical. Each test pair contributes one average over the four initializations to the intervals. The replay is a reproducibility check on the same hardware and seeds.

From experiments/HCWM_32_314, use a fresh directory.

```bash
JOBS=3 bash study329/run.sh study329/replay
(cd study329/replay && sha256sum -c ../results/outputs.sha256)
```

In models.zip the dense, last and payoff prefixes identify the training conditions. Each NPZ contains selector arrays w0 through w4, loaded with study328.policy.Selector.load. The two prediction conditions add decoder arrays w5 through w8. Text files preserve training loss by epoch. The training objectives have different units.
