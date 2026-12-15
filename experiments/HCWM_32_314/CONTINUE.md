# Active checkpoint · HCWM 3.30

[3.30](study330/PLAN.md) tests the frozen networks against a last-match rule on matched sensor changes. If study330/results/outputs.sha256 is absent, run the published plan from a clean checkout. Otherwise check the results and replay before moving on.

# Continue from HCWM 3.29

[3.29](study329/README.md) finished and its [replay](study329/RUN_LOG.md) matched. Controller accuracy reached 86.48% from ordinary action prediction. Test a most-recent-informative-event baseline in 3.30. Two check endpoints still missed their thresholds. Keep the old criteria intact.

## Recovery for HCWM 3.28

[3.28](study328/README.md) and its [replay](study328/RUN_LOG.md) finished. The online selector reached 53.49% with reward and 85.28% with privileged training identities. 3.29 used naturally observed responses without hidden identity labels.

## Recovery for HCWM 3.27

[3.27](study327/README.md) and its [replay](study327/RUN_LOG.md) are complete. Stronger survival pressure gave a small gain with supplied scores. The full criterion failed. 3.28 tested a small online learner. Keep auxiliary identity diagnostics separate from payoff learning.

## Recovery for HCWM 3.26

[3.26](study326/README.md) finished. [Reproduction](study326/RUN_LOG.md) matched every saved output. The memory intervention helped, but the hand-coded counter did better. 3.27 tested evolutionary pressure. Publish and verify plans and code before running.

## Recovery for HCWM 3.25

[3.25](study325/README.md) is complete and verified. The [replay commands](study325/RUN_LOG.md) regenerate all results. Knowing which body was active helped all four endpoints. Keeping sixteen separate time bins did not resolve autonomous identification. 3.26 tested interactions and retained action strengths. Keep privileged identity out of fitting. Follow [WORKFLOW.md](WORKFLOW.md).

## Earlier recovery points

### HCWM 3.24

[3.24 report](study324/README.md). On hcwm-23 the 3.22, 3.23 and 3.24 completed runs were each reproduced in a second directory. All 3.24 files are saved and no training process needs to stay alive. Independent Level 9 remains unresolved.

## Result to carry forward

[3.22](study322/README.md) showed a network could largely ignore unreliable movement. [3.23](study323/README.md) passed all seven reliability bounds with supplied maps. A simpler counter still scored higher. [3.24](study324/README.md) removed those maps. On opposite rankings the model achieved only 50.20–50.46% in the four tests. Ten of twenty bounds passed. These experiments have different outcomes and their headline percentages are not directly comparable.

### Original 3.25 proposal, now tested

Separate missing information from a learning failure. On fresh matched episodes, first measure how reliably an evaluation-only diagnostic with known active channel can order the responses when given the same compressed state history. Compare it with an otherwise matched learner using the uncompressed sequence. Include a shuffled-route control and a simple similarity baseline. Hold the marginal outcome rates, input history and interventions fixed. Preserve the active-versus-partner opposite-order subset as a primary endpoint, separately for answers and checking. Keep privileged inputs outside the autonomous learner. Publish the plan, executable code and criteria first, verify that commit, then run and save results in a different commit. See [workflow](WORKFLOW.md).

## Restore and verify

From the repository root, use a clean checkout of hcwm-23.

```bash
cd experiments/HCWM_32_314
python -m pip install -r requirements.txt
python unpack.py
for v in 322 323 324; do
  sha256sum -c study$v/protocol.sha256
  (cd study$v && sha256sum -c outputs.sha256)
done
```

Run 'JOBS=4 bash study324/run.sh' in a fresh copy to regenerate the latest study. Compare the generated files to the saved checksums. The two regression fits are in study324/weights.npz. See [the 3.24 guide](study324/README.md) for the array layout.

Run 'JOBS=4 bash study323/run.sh' to reproduce 3.23 in a fresh copy. To evaluate without training, extract study323/checkpoint.zip and use Interactions.load from study323/policy.py. The files adapt0 through adapt3, blind0 through blind3 and direct0 through direct3 have NPZ format. Set direct=True for the last group. The prior baseline uses study322/checkpoint.zip and study321/checkpoint.zip.

The [separate counterfactual series](../HCWM_counterfactual/README.md) starts at the 3.1 bodies and uses its own local numbering. The [HCWM 2.3 follow-up](../HCWM_23/adjusted/README.md) tests signal selection under equal validation budgets.

## Earlier recovery notes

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

## Checkpoint procedure

[Publish the experiment note and runnable code first](WORKFLOW.md). Verify the GitHub revision before execution. Keep results and interpretation in a separate follow-up commit. In an authenticated clone, `bash checkpoint.sh` pushes the current branch without force and verifies the remote head. The script does not run in the background.
