# HCWM 3.31 | Restart from the source checkpoint

[Study plan](PLAN.md) · [Source and inputs](protocol.sha256) · [Publication procedure](../WORKFLOW.md)

This checkpoint contains a proposed experiment. No result is claimed. The starting revision on hcwm-23 is 5dcc543de5fb345d5403eda496253ee6670cf618. A clean replay of 3.30 at that revision matched the four published tables and their manifest exactly.

1. Inspect the remote head and this directory first. Do not start a second run when an outputs checkpoint already exists. Push the plan, sources, restart notes and manifest to hcwm-23 and verify the remote revision and files before compiling or testing. Preserve intervening changes.
2. Use a clean checkout of the verified revision. From experiments/HCWM_32_314 run the first block. It requires Bash, GNU tools, g++ and Python 3.12 with the repository dependencies. For comparison, 3.30 used g++ 14.2.0 and Python 3.12.16. Native CPU flags can change numerical results. Use a fresh output path for every attempt.
3. Publish and verify all outputs before replay. If execution fails, retain the log, losses, partial weights and measurements. Record and publish the failure before publishing a correction. Never revise a prespecified threshold in response to results.
4. Run the second block in a clean checkout of the verified outputs. Preserve both sets on any mismatch. Record the outcome, interpretation and restart instructions in a follow-up commit. Update the parent continuation file. Keep the study plan immutable.

```bash
python -m pip install -r requirements.txt
python unpack.py
sha256sum -c study331/protocol.sha256
JOBS=4 EVAL_JOBS=2 bash study331/run.sh study331/results
(cd study331/results && sha256sum -c outputs.sha256)
```

```bash
python unpack.py
JOBS=3 EVAL_JOBS=1 bash study331/run.sh study331/replay
(cd study331/replay && sha256sum -c ../results/outputs.sha256)
diff -r study331/results study331/replay
```

The four final selectors reload with Tracker.load from study331/learner.py and the corresponding tracker0.npz through tracker3.npz. Use the matching decoder in study330.study.load()[rep][1] and the 3.26 regression returned by study328.study.base(). The saved weights support evaluation. Restart fitting from the specified seeds for an exact replay. Recovery counts and paired eligibility are in recovery.csv and paired.csv. The direction and per-fit data are in channels.csv and choices.csv. Check summary.csv, criteria.csv, audit.csv, all losses and run.log before interpreting any average.
