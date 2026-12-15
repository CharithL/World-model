# Continue from HCWM 3.15

## Starting point

Latest completed study is 3.15. The next unused label is 3.16. Level 9 remains open. The narrow finding is that hidden activity beyond the three baseline scores carried useful information about the effects of an intervention. A direct, equally informed policy remained competitive. The earlier response-only and checking-only causal edits failed the joint selectivity requirement.

From the repository root run these commands to restore and validate the files.

```bash
cd experiments/HCWM_32_314
python -m pip install -r requirements.txt
python unpack.py
python check.py
```

To regenerate just the most recent matched-score evaluation from the frozen 3.14 models use the following.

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

## Suggested next test, not run

A useful next experiment would distinguish an estimate of a controller's replaceable mechanism from a fixed mapping of activity to relative reward. Randomly switch between two independently trained controller bodies within an episode. During calibration expose the learner to the observable consequences of its own actions and a matched passive replay. Give both arms identical public signals. Allow a later intervention that breaks the training correlation between the two streams. Before observing the outcome, require predictions on a held-out controller and an unseen goal combination. Include a matched direct policy with the same history, inputs, capacity and update count. Test both event-specific edits and a held-out body swap. Decide in advance what would falsify the claim, use fresh data and retain all earlier failures.

Even a successful transfer result would distinguish specified models. Any unrestricted policy could in principle implement the same input-to-choice function. An independent scientific claim about a reflective self-model requires a definition of its causal organization, observable alternatives and a reason those alternatives would fail.

## Checkpoint procedure

Commit the plan before scoring. Commit code, aggregate results and a checksummed archive of the raw outputs at each subsequent step. Keep the original stage files intact. The stage archive names and counts in the validation scripts describe the completed series. Extend the checks explicitly for new studies. Run `bash checkpoint.sh` from this directory after each commit in an authenticated GitHub clone. It pushes the current branch without force and checks its remote head. The script does not run in the background.
