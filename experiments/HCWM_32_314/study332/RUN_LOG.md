# HCWM 3.32 execution and restart record

## History

The base [3.31 checkpoint](https://github.com/CharithL/World-model/commit/0ee1d5ab50e5f1d9944a36c4721d820735f5d1e0) was restored at tree `31716acaed5b972049ab8f07f2e510ed069274a2`. Work was published on hcwm-23 on 15 December 2026. See the [workflow](../WORKFLOW.md).

- The [source checkpoint](https://github.com/CharithL/World-model/commit/c1b87bf7fd6402a8d2d3364d770b7f7ea3da657c) was published and verified before any new compilation or execution. The Git tree `82bf5b3c1bdd43d31c642fa6a77c902787d2d317`, branch head and ten changed Git blob identifiers matched. The 54 entries in the parent protocol and all 17 in the study manifest passed. The original restart guide remains available in that revision. The protocol and all executable files are unchanged.
- The first run used JOBS=7 and EVAL_JOBS=3. All 16 new validation and transfer bodies completed their archived training recipe. Both directions cleared the sample minimum. The four selectors, four decoders and value model were held fixed. All assertions passed, including agreement of recorded scores and actions, timing bounds, matching query tasks and masks, the adaptive rule's relabelling symmetry and zero regret under joint oracle substitution. There were no execution failures. The [two failed study thresholds](results/criteria.csv) include the primary test. The [stopping decision](results/decision.txt) applies to the frozen selector series.
- The [first outputs](https://github.com/CharithL/World-model/commit/09d2bdcfc8e8bf28e9cd8e84a085afb40c618e06) were published before replay. Tree `ae038c2edab2555ff3e41a55e36b9d5047f8246e`, remote head and all 40 changed blob identifiers matched. The [manifest](results/outputs.sha256) covers 39 files. Its own file is counted separately.

## Replay

A separate clean worktree at the published outputs tree used a fresh archive extraction, JOBS=8 and EVAL_JOBS=6. Both source manifests and the first results manifest passed before the new run. After execution, all 39 replay files passed the original SHA-256 checks. A recursive byte comparison also matched the manifest itself, for **40 identical files**. This verifies reproducibility on the same cases. It adds no independent observations.

## Clean restart

Use the [first outputs](https://github.com/CharithL/World-model/commit/09d2bdcfc8e8bf28e9cd8e84a085afb40c618e06) tree or the completed study checkpoint in a clean checkout. Run from experiments/HCWM_32_314. Provide at least 6 GB of free working disk space, additional space for the checkout and dependencies, and enough RAM for the selected worker count. The simulator uses native CPU optimization. Different processors and numerical libraries may change floating-point results. The tested Linux environment used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3 and g++ 14.2.0.

```bash
set -eu
python -m pip install -r requirements.txt
python unpack.py
sha256sum -c study331/protocol.sha256
sha256sum -c study332/protocol.sha256
(cd study332/results && sha256sum -c outputs.sha256)
JOBS=8 EVAL_JOBS=6 bash study332/run.sh study332/replay
(cd study332/replay && sha256sum -c ../results/outputs.sha256)
diff -r study332/results study332/replay
```

Always supply a fresh destination. To repeat first-run parallelism, choose JOBS=7 and EVAL_JOBS=3 with another unused directory. If interrupted, check the remote branch, this record and [CONTINUE.md](../CONTINUE.md). Preserve partial results and failures. Verify any revision before execution. The script starts whole runs from seeds and does not resume midway.

## Data guide

- [PLAN.md](PLAN.md) fixes the seeds, samples, utility, arms, timing, exclusions, comparison signs and thresholds. [protocol.sha256](protocol.sha256) pins all new executable sources and the inherited manifest, checkpoints and inputs.
- [bodies.zip](results/bodies.zip) includes the 16 new binary models and 16 training histories. The old bodies are recovered by unpack.py. [calibration.npy](results/calibration.npy) has axes frozen fit, gate (learner then mixture), coefficient (intercept then slope). These are the only new diagnostic fits. Frozen model loading is in [diagnostics.py](diagnostics.py).
- Sixteen draw archives contain the exogenous paths that vary between paired lifetimes. Body histories, query outcomes, masks and candidate vectors regenerate from the pinned seeds. They are temporary simulator intermediates. The 12 detail archives contain one metrics table and one task-specific table per evaluation pair, preserving fit, direction, schedule, timing, method and denominators. Pairs 08–11 are reserved for validation.
- [eligibility.csv](results/eligibility.csv) gives original and transfer counts. [means.csv](results/means.csv) and [cells.csv](results/cells.csv) summarize the per-pair records. Mean count fields describe a single cell, not totals. In means, opp refers to both utility gaps being large with opposite rankings. In cells, opposite refers to the separate binary event criterion inherited from 3.31.
- [paired.csv](results/paired.csv) preserves contrasts by disjoint pairing. [contrasts.csv](results/contrasts.csv) gives t intervals and paired bootstrap sensitivity. The original, standard, scheduled panel supplies the five [criteria](results/criteria.csv). [retrospective331.csv](results/retrospective331.csv) is separate. The [run transcript](results/run.log) includes the source checks and execution stages.
