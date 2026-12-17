# HCWM 3.45E-I | Reproduction

[Protocol](PLAN.md) · [Status](../CONTINUE.md) · [Workflow](../WORKFLOW.md)

Python 3.12 and GNU coreutils are sufficient. The audit is deterministic and uses no external data, random sampling or previous weights.

```bash
cd experiments/HCWM_32_314/study345ei
work=$(mktemp -d)
bash run.sh "$work/first" 2>&1 | tee "$work/first.log"
```

Publish and verify the first output directory before replaying in another fresh directory. If `selection.csv` reports `NO_QUALIFYING_CELL`, stop before neural E-J.
