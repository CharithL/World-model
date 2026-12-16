# HCWM 3.43 | Run record and restart

Completed on 16 December 2026 on hcwm-23. No simulation is running. Start with the [results and limitations](README.md), [mathematical protocol](PLAN.md), [learning protocol](FIT.md) and [project workflow](../WORKFLOW.md).

| Checkpoint | Commit verified on GitHub | Tree |
|---|---|---|
| Exact code and decision rule | [0ed368a3](https://github.com/CharithL/World-model/commit/0ed368a38735722edaacc5bfa59270b286291aa9) | `0d88ac06020c7af4d62451bc525eb8b63661a30b` |
| Exact outputs | [620229f9](https://github.com/CharithL/World-model/commit/620229f9fcc8d6062011c3b0dfb02b4a9635e5d0) | `9720eba1d9514cf3a5c58497dc0a67694244a309` |
| Fit code and tests | [7560a949](https://github.com/CharithL/World-model/commit/7560a9493aef6bb8a7245b620e0e38d0e3b8ad4d) | `ad9b890cd4e4623e65f1f79199f268f1472c9f9b` |
| First fit outputs | [87568f7c](https://github.com/CharithL/World-model/commit/87568f7c7576274ce3452160f93df5cf26ecc849) | `7cb27f6976411676d9525e3ae6760cbc9bff8b59` |

Used separate local copies of the required files. Compared GitHub blob hashes with local Git hashes for study sources and dependencies before execution. Compared the published results with the local outputs before replay. The first branch read immediately after publishing the exact tables still reported the preceding revision. The next read confirmed the new commit, and file verification completed before replay. No force pushes.

The exact gate passed. A separate directory reproduced all five exact output files before the fits. The 40 calibration samples produced 40 internal and 40 paired external evaluations. All eight preregistered tests passed. After the fit outputs were published, another clean directory verified all 27 required input and output files against the remote revision. Both stages replayed exactly, including the two output manifests. There were no failed executions or revised thresholds. Intervals in criteria.csv are unbounded paired t intervals as specified. For the binary signature endpoint use the observed 39/40 directly rather than interpreting an upper interval endpoint above one as a probability.

## Reproduce both stages

Use a new checkout of hcwm-23 containing these outputs and verify the remote head per the workflow. From experiments/HCWM_32_314 under Linux with Python 3.12.16 and [pinned dependencies](../requirements.txt), use new replay destinations.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study343/bound.sha256
(cd study343/bounds && sha256sum -c outputs.sha256)
python -m study343.bound study343/check_bounds
(cd study343/check_bounds && sha256sum -c ../bounds/outputs.sha256)
diff -qr study343/bounds study343/check_bounds
sha256sum -c study343/protocol.sha256
(cd study343/results && sha256sum -c outputs.sha256)
bash study343/run.sh study343/replay
(cd study343/replay && sha256sum -c ../results/outputs.sha256)
diff -qr study343/results study343/replay
```

## Saved state

- [Gate](bounds/gate.csv) holds exact rational gaps and the frozen threshold. [Ports](bounds/ports.csv) gives reference values including early revelation. [Records](bounds/records.csv) shows each offer action. [Partitions](bounds/partitions.csv) contains 256 selective encodings per mirror. The ordinary port has identical distributions in both locations and all its partitions lose the purchase fee.
- [Training](results/training.npz) holds independent stream numbers and the original counts ordered by fit, record, route, action and binary consequence. Reconstruct the external table with the involution in [learn.py](learn.py). The omitted route has no calibration trials.
- [Parameters](results/parameters.npz) starts each array with fit and mirror indices. It holds record probabilities, weighted centers, loadings, scalar values, empirical predictions, ordered bin mappings and pooled predictions, port choices and action matrices. Unused groups are marked by NaN and unused code positions by −1. Original counts and the deterministic transform suffice to reconstruct all controls.
- [Outcomes](results/outcomes.npz) stores cells by fit, mirror, method, measure (net then replacement probability), true fault and offer. The archive includes method names, stage names, offer indices and prices. [Pairs](results/pairs.csv.gz) has each mirror separately and [seeds](results/seeds.csv.gz) averages the two. The selective column identifies the nominal button. In the alias condition that button physically passes through both stages. Three_correct records a chosen button and response map at counts 0, 1 and 2, not accuracy on all episodes.
- [Summary](results/summary.csv) and [criteria](results/criteria.csv) use tokens. The original [bound](bounds/outputs.sha256) and [fit](results/outputs.sha256) output manifests identify the reproducible files. Retain this checkpoint and introduce any changes in a separate study.
