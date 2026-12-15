# Continue from HCWM 3.19

## Starting point

Latest completed study is [3.19](study319/README.md). The next unused label is 3.20. Follow the [publication workflow](WORKFLOW.md). The 3.16 transfer failure was repaired using calibrated local maps and an explicit movement-matching rule. The strongest tested plain maps use the 3.18 archive with the 3.19 router. The smaller 3.19 maps use only the 3.16 warm-up data. Level 9 remains open.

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
for study in study317 study318 study319; do
  bash "$study/run.sh" || exit 1
  (cd "$study" && sha256sum -c outputs.sha256) || exit 1
done
```

## Suggested 3.20, not run

Test whether the association between a body and its local map can itself be learned. Hide the identities of the maps, randomize channel order between episodes and give the agent a limited sequence of observable action consequences. Compare with fixed, random and known assignments and a direct policy with the same evidence. Hold out controller pairs and test unreliable movement signals. Specify pass criteria before running. Do not silently supply the correct channel-to-map association.

## Checkpoint procedure

[Publish the experiment note and runnable code first](WORKFLOW.md). Verify the GitHub revision before execution. Keep results and interpretation in a separate follow-up commit. In an authenticated clone, `bash checkpoint.sh` pushes the current branch without force and verifies the remote head. The script does not run in the background.
