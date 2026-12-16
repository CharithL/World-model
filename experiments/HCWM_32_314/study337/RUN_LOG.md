# HCWM 3.37 | Verification, data and restart

## Publication record

1. The [3.36 checkpoint](https://github.com/CharithL/World-model/commit/1365a51e2fa69c1b6cc4beaafd943ef8f366c903) matched tree `63396d3027d3a42385a07cb78460b56f36a1a68a` on hcwm-23. No earlier fitted weights or external data entered the experiment.
2. The [plan and sources](https://github.com/CharithL/World-model/commit/7197d79a664e6432c4901c70b3279c3dafbcaf95) were published and verified before execution. The remote branch head, tree `193b1e6745368638a65789810581bc8506fdcbea` and ten file identifiers matched. The 13 [input hashes](protocol.sha256) passed. The original plan, executable sources and manifest remain unchanged.
3. Five workers completed the first run with no execution failures. The [audit](results/audit.csv) set a threshold of .022520112419744887 token before fitting. The primary and all eight secondary tests passed. When the supposed independent route was redirected, all 40 fits lost reward relative to ordinary access. That control and all other observed outcomes are included.
4. The [first results](https://github.com/CharithL/World-model/commit/6e82f567575f95f789c3199f3a47eed5f87d55b7) matched tree `2b3770f02d9cb817d2a511e40397accc25cc3df0` and all 18 remote file identifiers. Only then did replay start in a clean second worktree at the verified tree.
5. Four workers repeated the run after verification of both original manifests. All 17 [listed outputs](results/outputs.sha256) passed against the original hashes. A recursive comparison including the manifest matched all **18 files byte for byte**. No parameter, threshold, code or seed change was needed. This is computational reproduction on the original seeds.

## Reproduction

From experiments/HCWM_32_314 at the first results or completed revision, use a fresh replay directory. The tested setup was Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. Compression, numerical libraries and platform can affect byte identity.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study337/protocol.sha256
(cd study337/results && sha256sum -c outputs.sha256)
JOBS=4 bash study337/run.sh study337/replay
(cd study337/replay && sha256sum -c ../results/outputs.sha256)
diff -r study337/results study337/replay
```

Use JOBS=5 to reproduce the original parallelism. For a source-only restore use the [initial guide](https://github.com/CharithL/World-model/blob/7197d79a664e6432c4901c70b3279c3dafbcaf95/experiments/HCWM_32_314/study337/README.md). Check [CONTINUE.md](../CONTINUE.md), the current remote branch and the [workflow](../WORKFLOW.md) first. Preserve failures and partial results.

## Data and weights

- [Audit](results/audit.csv) records exact expectations for each price and panel before training. [Panels](results/panels.csv) reports measured values. Prices apply to testing, with a further .05 token for a backup. The primary price is .025. The field targeted is the fraction choosing the protection corresponding to the high-rate stage on single-high cases, including skipped protections in its denominator. The field single is net payoff on those same cases. Selectivity contrasts the two choices across the matched pair. [Conditions](results/conditions.csv) separates all four rate combinations.
- Each of the eight numbered archives in [results](results) contains five modelNN.npz files and each seed's armsNN.csv and cellsNN.csv. Each ZIP was verified against the original files before packing was completed. The [plan](PLAN.md) lists the streams to regenerate the raw events. The archives store sufficient statistics, fitted parameters, learning traces and per-seed measurements.
- To reconstruct policies, extract modelNN.npz, load it with numpy.load, and index priors and emissions by selected. Pass those arrays and reward to [beliefs](learn.py). Use the first returned item with plan and the desired price. For the direct table apply empirical to raw_n and raw_s. For the mismatch table use tally_n and tally_s. Use the appropriate [count index](world.py) in each case. The evaluation procedure in [evaluate.py](evaluate.py) includes all matched interventions.
- [Seed differences](results/paired.csv), [intervals](results/intervals.csv), [tests](results/criteria.csv), [decision summary](results/decision.txt) and [log](results/run.log) document the outcomes. The passive replay row is a same-transcript control, distinct from the separate clean computational replay.
