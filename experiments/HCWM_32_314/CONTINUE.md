# Continue from HCWM 3.16

## Starting point

Latest completed study is [3.16](study316/README.md). The next unused label is 3.17. Read the [experiment workflow](WORKFLOW.md) before starting. The 3.16 monitor failed to transfer to its unfamiliar partner. Its code and note were published before execution. Level 9 remains open. The narrow finding is that hidden activity beyond the three baseline scores carried useful information about the effects of an intervention. A direct, equally informed policy remained competitive. The earlier response-only and checking-only causal edits failed the joint selectivity requirement.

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

## Suggested 3.17, not run

Separate coordinate mismatch from controller specificity. Test an exactly function-preserving permutation of a familiar controller within the fast and slow unit groups. Keep the intervention on the corresponding units. Compare raw permuted inputs with a known inverse permutation and a learned alignment from separate calibration data. Evaluate genuine partner transfers separately. Keep the direct and score-only controls. State the criteria and limitations before execution.

## Checkpoint procedure

[Publish the experiment note and runnable code first](WORKFLOW.md). Verify the GitHub revision before execution. Keep results and interpretation in a separate follow-up commit. In an authenticated clone, `bash checkpoint.sh` pushes the current branch without force and verifies the remote head. The script does not run in the background.
