# 3.18 | Calibrated transfer repair

**All 32 engineering criteria passed.** The system now uses an explicit local map for each controller and matches its calibration command to the realized movement. The mappings learn only from pre-change hidden states and ordinary visible scores on separate bit-readout tasks. Neither base controllers nor previous monitors were retrained. This is an engineered change to the system, not independent emergence of Level 9.

[Published protocol and code](https://github.com/CharithL/World-model/commit/f6027b7e0080352047aeb272762787cad1fbbdfe) · [Plan](PLAN.md) · [All intervals](summary.csv) · [Pairs](pairs.csv) · [Monitors](seeds.csv) · [24 calibrated maps](maps.zip)

| Decision | Task | Original approach on fresh data | Calibrated partner accuracy, nominal 95% interval | First trial after switch | Both routes correct | Simpler map |
|---|---|---:|---:|---:|---:|---:|
| Answer | Majority | 35.02% | 98.81% [98.46, 99.15] | 98.79% | 97.62% | 98.92% |
| Answer | Parity | 38.68% | 98.29% [97.50, 99.08] | 98.33% | 96.62% | 98.62% |
| Check | Majority | 45.19% | 93.63% [92.89, 94.37] | 93.35% | 87.55% | 94.99% |
| Check | Parity | 45.51% | 92.99% [92.01, 93.98] | 92.90% | 86.58% | 94.69% |

These are choices on cases in which only the named event differs across controllers. Means and intervals use twelve independent pair averages. All-task event accuracies including non-conflicts were 99.47%, 99.16%, 95.41% and 93.93% in table order. The two directions in each pair exchange the definition of home and partner. Results for the repaired system are therefore symmetric. The controls retained the 3.16 architecture but used the new score-scaling data.

## What mattered

- With the other body's map substituted, partner accuracy fell to 48.3–49.9%. Body-specific calibration mattered. A simple pass-through of the original scores produced 53.8–59.1%.
- Sending an active controller's state to its own 3.14 monitor with a duplicate in the idle channel reached 64.4–69.2%. That control has additional body-specific information and a distribution shift. It is a diagnostic.
- The prespecified repair adds the predicted change to the measured original scores. A simpler control uses the predicted scores directly. It performed numerically better in every cell, especially for checking. Treat that as an observation for independent follow-up.

Separate calibration required 32,768 ordinary contexts per body. The chosen scores are explicit targets, and the experimenter supplied the sign operation, the routing rule, native map correspondence and payoff function. These advantages preclude conclusions about unassisted transfer or self-awareness. A model trained only on rewards might not recover this solution.

Run `bash study318/run.sh` from the parent directory, then `(cd study318 && sha256sum -c outputs.sha256)`. A clean working-directory rerun reproduced the three CSVs and the model archive exactly. Each NPZ stores a score scale plus the weights and biases of a 32–64–32–3 tanh network with linear final layer. See [adapter.py](adapter.py).
