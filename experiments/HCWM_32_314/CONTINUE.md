# Continue from HCWM 3.21

## Starting point

Latest completed study is [3.21](study321/README.md). The next unused label is 3.22. Follow the [publication workflow](WORKFLOW.md). All 12 planned criteria passed. Recent outcomes helped the agent identify its controller without movement feedback. A false current signal still overwhelmed that evidence. Independent Level 9 remains open.

From the repository root run these commands to restore and validate the files.

```bash
cd experiments/HCWM_32_314
python -m pip install -r requirements.txt
python unpack.py
python check.py
```

To reproduce 3.16, run `bash study316/run.sh` followed by `(cd study316 && sha256sum -c outputs.sha256)`. It reuses 3.14 weights without fitting new ones.

To regenerate just the 3.15 matched-score evaluation from the frozen 3.14 models use the following.

```bash
bash matchdata.sh
bash batch.sh matched
python summarize.py matched
python compare_saved.py
```

- Seeds are 31101–31124 throughout. Load the base recurrent networks from `base/contrast/main/SEED.bin` with `base/contrast/net.hpp`.
- `audit.loadnets` reads `weights/SEED_invert_delayed.npz`, `weights/SEED_invert_direct.npz` and `weights/SEED_invert_pref.npz`. Each contains an encoder and a scalar relative utility model. See [matched.py](matched.py) for the exact order of inputs. In each NPZ, parameter pairs are weight matrices and biases. The encoder always ends in tanh. The head ends in an affine scalar. Optimizer moments are not saved. The frozen models support evaluation or new training stages, not an exact mid-update restart.
- `A` denotes tentative answer and `C` denotes requesting a check. Task 1 is majority and task 2 is parity. In the CSV summaries the first header groups the mean, lower and upper bounds. Outcomes are fractions unless marked as counts, distances or changes in utility. The per-seed CSVs preserve the paired data.
- The full archived source and weights through 3.1 are recovered under `original/`. Reconstructed experiments are separate. The temporary raw caches are reproducible and are excluded from Git. If a replay differs, retain the deviation and inspect compiler, BLAS, seeds and task splits before drawing a new conclusion.

## Reproduce the diagnosis and repair

From this experiment directory use the commands below in a disposable checkout. Each study has a separate plan, code, results and checksums. The 3.19 run needs the saved 3.18 maps. They are already in GitHub.

```bash
for study in study317 study318 study319 study320 study321; do
  bash "$study/run.sh" || exit 1
  (cd "$study" && sha256sum -c outputs.sha256) || exit 1
done
```

## Recover 3.20

The [checkpoint](study320/checkpoint.zip) contains eight trained networks, loss traces and per-initialization tables. Use the original 3.19 maps and the [3.20 selector](study320/selector.py). For just this study, run `bash study320/run.sh` from the experiment directory, then `(cd study320 && sha256sum -c outputs.sha256)`. This regenerates the fixed data and refits both policies. For evaluation without fitting, extract the checkpoint and use Policy.load as described in the [study report](study320/README.md).

## Recover 3.21

Run `bash study321/run.sh` and then `(cd study321 && sha256sum -c outputs.sha256)` from this experiment directory. Keep the 3.19 maps and 3.20 checkpoint in place. The [3.21 checkpoint](study321/checkpoint.zip) contains temporal and direct models numbered 0–3, losses and per-initialization measurements. Extract into a separate directory and pass its path as a pathlib.Path to `study321.evaluate.load` to load these models alongside frozen 3.20 selectors. The [run log](study321/RUN_LOG.md) records the tested environment.

## Suggested 3.22, not run

Can the agent learn when to distrust movement? Compare reliable and persistently inverted sensors that change without warning. Hold the current command and movement fixed across matched histories with different evidence about reliability. Include a recent-outcomes baseline, a movement-only baseline and observationally identical cases. Separate wrong cues from real controller switches. Evaluate on fresh episodes and reserve new controller pairs where feasible. Publish criteria, notes and code before execution.

## Checkpoint procedure

[Publish the experiment note and runnable code first](WORKFLOW.md). Verify the GitHub revision before execution. Keep results and interpretation in a separate follow-up commit. In an authenticated clone, `bash checkpoint.sh` pushes the current branch without force and verifies the remote head. The script does not run in the background.
