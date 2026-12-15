# HCWM 3.32 | Tracking, value prediction and decisions

[Prospective protocol](PLAN.md) · [Source and input hashes](protocol.sha256) · [Workflow](../WORKFLOW.md)

At the source checkpoint verify the remote branch head and the published files before execution. Use a clean checkout of hcwm-23. Run from experiments/HCWM_32_314 with Python 3.12, g++ and at least 6 GB of free working disk space. Use a fresh output path. The runner refuses to overwrite an existing directory.

```bash
set -eu
python -m pip install -r requirements.txt
python unpack.py
sha256sum -c study331/protocol.sha256
sha256sum -c study332/protocol.sha256
JOBS=7 EVAL_JOBS=3 bash study332/run.sh study332/results
(cd study332/results && sha256sum -c outputs.sha256)
```

Publish all results, including failures, and verify the remote revision before replaying. At a checkpoint containing results without a run record, use a separate clean checkout at that tree. Restore dependencies and archives as above, verify the two source manifests, then run the following.

```bash
set -eu
(cd study332/results && sha256sum -c outputs.sha256)
JOBS=6 EVAL_JOBS=2 bash study332/run.sh study332/replay
(cd study332/replay && sha256sum -c ../results/outputs.sha256)
diff -r study332/results study332/replay
```

Save both directories on any discrepancy. Otherwise record shared hashes and the number of identical files including the manifest. No further study is authorized by the runner.
