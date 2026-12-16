# HCWM 3.41 | Run record and restart

On hcwm-23 the [source and plan](https://github.com/CharithL/World-model/commit/6c8bb652c178b67a83a248714e797778d1b3013d) matched the complete local tree `79fbb1d5f671aebd7ec091326169377d88c240a5` before execution. All [input hashes](protocol.sha256) passed. The [first outputs](https://github.com/CharithL/World-model/commit/891112b3532ff6e77ba9c4056c1596de89911326) were pushed and verified against tree `e5ce53aaccc3726dcf9542a015fa6ba66afb1fbc` before replay. All [output hashes](results/outputs.sha256) matched in a separate clean worktree. Recursive comparison included the manifest.

All 13 files matched exactly on replay. The reward test and five of seven secondary tests passed. Both private-component tests failed. The 40 training count tables and state embeddings are in results/training.npz. In results/parameters.npz, prob is the packet law, base the conditional mean, axis the singular direction, choice the selected port and action the terminal readout. Each first axis is fit index. The four pairs archives contain all policy-by-location-by-route expectations for ten fits each. Fault 0 denotes memory, 1 relay. Shared is the reuse flag for the faulty component. Net is in tokens, and correct is the expected fraction of precisely targeted actions. No held-out answers entered training.

## Reproduce from experiments/HCWM_32_314

Use a clean checkout of the results revision or completed study, Linux, Python 3.12.16 and the pinned packages. Check the remote branch and [workflow](../WORKFLOW.md) before any new experiment. Keep all partial attempts. Never overwrite results.

```bash
set -eu
python -m pip install -r requirements.txt
sha256sum -c study341/protocol.sha256
(cd study341/results && sha256sum -c outputs.sha256)
bash study341/run.sh study341/replay
(cd study341/replay && sha256sum -c ../results/outputs.sha256)
diff -r study341/results study341/replay
```
