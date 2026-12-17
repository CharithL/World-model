# HCWM 3.45E-J | Reproduction

[Protocol](PLAN.md) · [Status](../CONTINUE.md) · [Workflow](../WORKFLOW.md)

Requires Python 3.12 and NumPy. From this directory:

```bash
work=$(mktemp -d)
JOBS=4 bash run.sh "$work/first" 2>&1 | tee "$work/first.log"
```

The run regenerates every synthetic stream from the frozen seeds, trains all 16 networks and saves parameters, loss traces, per-seed measurements, aggregate decisions and hashes. Publish and verify the first directory before replaying with a different worker count.

Use an absolute output path. The E-I selection file must be present beside this study in the repository. The runner verifies input hashes, checks derivatives and the E-I dynamic value, then trains 16 paired sets of networks. The weights files use row-major order for matrices. The frozen generators and roles reconstruct the synthetic streams. Use JOBS=2 for replay and compare both manifests and logs.
