# HCWM 3.45D | Learning when to revise

[Protocol and 28 tests](PLAN.md) · [Monitor](monitor.hpp) · [Simulation](study.cpp) · [Analysis](score.py) · [Inputs](sources.sha256) · [Earlier replay](../study345c/REPLAY.md)

This file describes the pre-execution checkpoint. Check [CONTINUE](../CONTINUE.md) for the latest run status. Use the full source commit for replication. All code must be on GitHub before execution. Requires Linux x86-64, GCC 14.2, OpenMP, Python 3.12 with [pinned versions](../requirements.txt). No GPU. The 3.45B and C folders are required.

```bash
set -euo pipefail
: "${SHA:?Set SHA to the full published 3.45D source commit}"
git clone --single-branch --branch hcwm-23 https://github.com/CharithL/World-model.git world-d
cd world-d
git merge-base --is-ancestor "$SHA" origin/hcwm-23
git checkout --detach "$SHA"
test "$(git rev-parse HEAD)" = "$SHA"
cd experiments/HCWM_32_314/study345d
sha256sum -c sources.sha256
python3 -m venv /tmp/hcwm-d-venv
source /tmp/hcwm-d-venv/bin/activate
python3 -m pip install -r ../requirements.txt
bash run.sh check
bash run.sh run /tmp/hcwm-d-first 8
```

Repeat the run command with the same directory for a verified batch resume. Never mix input hashes. A completed directory is verified and left alone. Save outputs to GitHub and verify before the independent replay. Use a second unused path and a different worker count.

```bash
bash run.sh run /tmp/hcwm-d-replay 6
bash run.sh compare /tmp/hcwm-d-first /tmp/hcwm-d-replay
bash run.sh rescore /tmp/hcwm-d-first /tmp/hcwm-d-rescored
```

## Records

The output manifest covers five CSVs, checks, input and raw hashes and 32 lossless XZ files containing the original 32 CSVs with headers. No need to commit the binary engine or duplicate raw copies. To analyze an output checkpoint use the rescore command on the published results folder. It checks the hashes and reconstructs the statistics from the archives. A run writes metadata for each 64-lineage block. The practice history has one row per lineage, episode and source. Proposal, decision, rerouting and write counts cover the episode. Win, trial and offset columns are cumulative, with w-prefixed counts limited to writes.

The main records have 89 rows per lineage across four natural worlds and four controlled conditions. Source 0 is intact, 1 has the simulated routing fault. Birth is the number of batches completed at promotion, 0 in probes and −1 if absent. Initial and final masks are decimal bitsets, −1 if absent. Target has no causal meaning in stationary A. Gain uses points above the restricted reference, postgain uses the postcommit window. Stable and behavior are window indicators. Endmask describes the whole life. Damaging drop counts any deletion of a target member over the whole life. First fields refer to the first completed shadow decision only. Absent time and row are −1. Unused numeric fields are zero. First old and new are frozen coefficients. First LL and prior are measured in natural log units. Only L8 stores the matched fork duration and effect. The fork table reports first-gate contrasts against L8. Tests and groups are confirmatory, summary, learning and forks are descriptive. The 12 practice worlds are independent of assessment conditional on lineage memories.

If an implementation failure occurs, retain its trace and any usable output. Publish and verify a minimal correction before retrying. Keep the scientific endpoints fixed.
