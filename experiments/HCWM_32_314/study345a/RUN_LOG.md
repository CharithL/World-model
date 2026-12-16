# HCWM 3.45A | Execution and restart

[Interpretation](README.md) · [Approved V3](PLAN.md) · [Frozen protocol](PROTOCOL.md) · [Output guide](DATA.md) · [Repository workflow](../WORKFLOW.md)

Run on 16 December 2026 on hcwm-23, starting from the [completed 3.44 checkpoint](https://github.com/CharithL/World-model/commit/24e707b0db1367b05df50e3b8305dcce6fe6e456). Mathematical feasibility only. No neural parameters were trained.

| Checkpoint | Published commit | Tree |
|---|---|---|
| V3, reference rates, code and decisions | [19601230](https://github.com/CharithL/World-model/commit/19601230f58ace4de2320e3db1fac57b32228a2e) | `a4105ec1699a46796e853c7596eaecf3bf79f736` |
| Exact and online results, data guide and timing | [f3b93f4b](https://github.com/CharithL/World-model/commit/f3b93f4b8aa6b56b1984384837aaaefdce2f717c) | `5de996cc6e9d7a1814cac8810a950d6303469633` |

## Provenance

Verified the remote tip and nine published Git blob hashes before compiling or running any study code, including the timing test. The two inherited files in the [source manifest](protocol.sha256) also matched the branch. Used Linux x86-64, GCC 14.2.0, Python 3.12.16 and SciPy 1.17.0. The V3 source has SHA-256 `b03f47d3263997fe6c63d3f06bdfd6cd0d5cb0dde0b3b0fa572f4804fa4d23e0`. [Reviewer input](reference_rates.csv) has SHA-256 `51193d0a5586a787ee9d55681530b2a1b45f300c8bedc7683cca805c8f675b41`. All six calculated rate differences from this reference were below 1e-16 nats per decision.

All 12 rational and schedule checks passed. Independent long-double recursion agreed within 1e-11 on 49,152 predictive deviations. The [benchmark](benchmark.log) used 24 separate paths and eight workers. It achieved 68.42 million decisions per second. The [first full kernel](speed.log) ran in 146.169 seconds at 92.28 million decisions per second with eight workers. These are measured kernel times for this compiled implementation. Exact calculations, compilation, compression, statistical analysis, publication and verification are outside these timings. The original conditional estimates in V3 assumed much lower throughput. No schedule or sample reduction was needed.

Verified the 32 published result-commit files against the remote branch before replay. The replay used a separate directory populated from the source commit, including the two inherited files. Ran the same commands and samples with seven workers. The [replay kernel](replay-speed.log) took 143.421 seconds. All 28 deterministic output files, the manifest and all 32 raw batches matched byte for byte. Total main decisions including replay were 26,977,763,328. No failed executions, altered gates or excluded lifetimes. Timing logs vary by machine and are outside the manifest. Both preregistered comparisons passed. The replay reused the same streams to check reproducibility. It contributes no additional statistical sample.

## Repeat

From a clean checkout of the completed hcwm-23 branch, verify the remote source history and install the dependencies. From experiments/HCWM_32_314/study345a, use an unused absolute destination.

```bash
set -eu
python3 -m pip install -r ../requirements.txt
sha256sum -c protocol.sha256
(cd results && sha256sum -c outputs.sha256)
dest=$(mktemp -d)
bash run.sh "$dest/run" 7
ref=$(realpath results/outputs.sha256)
(cd "$dest/run/results" && sha256sum -c "$ref")
diff -qr results "$dest/run/results"
```

The [output manifest](results/outputs.sha256) has SHA-256 `c6efd7148badec76c64d89ff6f009651fbf5920f858aca1b376ba4ec1ded06a1`. Raw batches contain the same L, B and E rows stored in the compressed, labeled per-cell tables. Resume instructions for interruption are in the [protocol](PROTOCOL.md). No job is queued. Stop here for a separate decision on 3.45B.
