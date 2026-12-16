# HCWM 3.38 | Execution record, reproducibility and restart

## Publication sequence on hcwm-23

1. The [3.37 checkpoint](https://github.com/CharithL/World-model/commit/0caf37348081d87411fbb0a76dfa50f4aebddbfc) matched local tree `c1e9ea4e5acd6fc31d4f4451966d09b9c31e4b65`. All 3.37 source and output hashes passed. The only learned inputs were the 40 archived 3.37 mixture and count fits.
2. The [prospective sources](https://github.com/CharithL/World-model/commit/1c7c24fa6487cde06e42ac403552bd1d5e03352d) were pushed before execution. The remote branch head, full tree `02e6a830e52c57612a3c45cfc78439d0800b5dfd` and ten changed file identifiers were verified. All 22 hashes passed. The exact calculation fixed the minimum effect at .010316166848754946 token.
3. **First run failed during aggregation.** After all seed evaluations had finished, the default CSV reader interpreted the literal label `null` as missing data and omitted that panel in grouping. The error was `KeyError: 'null'`. The [failure archive](https://github.com/CharithL/World-model/commit/8ff749f7460139fb6732f1481d18a06ab6ebd3ae) was published and verified before the correction. Tree `17d187e5265fc91173089e30663ad2771c43f1df` and 13 files matched. Extraction, a recursive comparison and [raw hashes](failed01/raw.sha256) verified every one of the 209 available files. See [failed01](failed01/README.md) and [traceback](failed01/run.log). Do not use the incomplete grouped tables from that attempt.
4. The [correction](https://github.com/CharithL/World-model/commit/6c33f237c74512e24247be2b009b95c310653e7c) changed only the CSV parsing option in report.py, its manifest hash and recovery documentation. The branch, tree `d547adec5f9d5db2e3d4e3b8b18a274d888a3b06` and three changed files matched before the retry. The design, seed list, plan, prices and decision rules never changed.
5. A full run in a fresh directory used five workers. All **200 per-seed files** extracted from the corrected ZIPs matched the first attempt byte for byte. The corrected tables contain all 45 method by panel rows and 480 phase summaries. The primary test missed the minimum effect, so no secondary result is confirmatory.
6. The [completed outputs](https://github.com/CharithL/World-model/commit/0d4aa057aac19d176058e576e15582f40f7505b1) matched the branch head, tree `37e0c9e6769aad2f2d7965580a48f19bf5e95853` and all 22 file identifiers before replay.
7. A second clean worktree at the output tree verified the source and results manifests, then used four workers. All 21 hashed files passed against the [original successful manifest](results/outputs.sha256). A recursive comparison including the manifest verified all **22 files byte for byte**. Computational reproduction used identical seeds.

## Restore and reproduce

From experiments/HCWM_32_314 in a clean checkout of the completed outputs or final record, on Linux with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. Use a new output directory each time. Numerical and compression libraries can affect byte identity.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study338/protocol.sha256
(cd study338/failed01 && sha256sum -c archive.sha256)
(cd study338/results && sha256sum -c outputs.sha256)
JOBS=4 bash study338/run.sh study338/replay
(cd study338/replay && sha256sum -c ../results/outputs.sha256)
diff -r study338/results study338/replay
```

For the corrected run's original parallelism use JOBS=5. To check the corrected outputs against the failed attempt, use the following from experiments/HCWM_32_314.

```bash
set -eu
target=$(mktemp -d)
for file in study338/results/seeds*.zip; do unzip -q "$file" -d "$target"; done
grep -E '[0-9][0-9]\.(csv|npz)$' study338/failed01/raw.sha256 > "$target/individual.sha256"
(cd "$target" && test "$(wc -l < individual.sha256)" = 200 && sha256sum -c individual.sha256)
```

If interrupted, check the remote branch head, [CONTINUE.md](../CONTINUE.md) and [workflow](../WORKFLOW.md). A source-only restore should use the [corrected source revision](https://github.com/CharithL/World-model/commit/6c33f237c74512e24247be2b009b95c310653e7c). The earlier revision preserves the original reporting error.

## File guide

- [Opportunity](results/opportunity.csv) and [threshold](results/threshold.txt) describe the known-law calculation. The [plan](PLAN.md) fixes all seeds and sample sizes. [Policy](policy.py) loads each archived 3.37 fit. [Design](design.py) reconstructs all draws. No additional fitting occurred. Only route weights or direct reward estimates change during each lifetime.
- Eight ZIPs in [results](results) contain five seeds each. For seed NN, armsNN.csv stores the full-lifetime means and stagesNN.csv breaks out the first 32, final 192 and all decisions. curveNN.csv gives matched 32-decision bins and delayNN.csv stores the timing estimates. stateNN.npz contains cuts and final. The latter has axes for four stateful methods in [method order](policy.py), 320 lifetimes in [panel order](design.py) with 64 per panel and two routes A and B. The initial learned models remain in the hashed [3.37 archives](../study337/results). Raw event streams regenerate from seeds.
- [Panels](results/panels.csv) reports net, gross, test purchases, purchases via live or inactive routes, backups and safe acceptances. In the original condition, wasted counts any ordinary test. Ordinary repeats can still help infer aggregate noise. In [stages](results/stages.csv) the alternative and outage labels both fall inside the continuous original rerouting period. The [trajectory](results/trajectory.csv) and [chart](results/choices.svg) describe only the matched condition. [Lag by seed](results/lag_by_seed.csv) marks failures to reach the response threshold by 512 as 544 and censored. [Latency](results/latency.csv) aggregates these codes.
- [Paired contrasts](results/paired.csv), [nominal intervals](results/intervals.csv), [criteria](results/criteria.csv), [decision](results/decision.txt) and [execution log](results/run.log) retain all outcomes. When reading panel CSVs in pandas use `keep_default_na=False`. The crossed field records whether a statistic cleared its own cutoff. The passed field also applies the primary gate.
