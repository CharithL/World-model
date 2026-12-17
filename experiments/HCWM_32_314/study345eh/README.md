# HCWM 3.45E-H | Reproduction

[Protocol](PLAN.md) · [Status](../CONTINUE.md) · [Workflow](../WORKFLOW.md)

Use Python 3.12 and GNU coreutils. No random sampling, external data or previous weights are used.

```bash
cd experiments/HCWM_32_314/study345eh
work=$(mktemp -d)
bash run.sh "$work/first" 2>&1 | tee "$work/first.log"
```

Publish and verify the first outputs before replaying in a fresh directory. Grid values are floating-point dynamic-programming results. The selected cell follows the prospective qualification and ranking rule in the protocol.
