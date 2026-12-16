# HCWM world-model experiments

How far can local synaptic learning, evolutionary selection and sensory experience take an agent toward learning a causal model of its environment and itself?

Start with [HCWM 2.1](experiments/HCWM_21/README.md) for the self versus world experiment. The evolved agents adapted to recent remedy outcomes. A simple stay/switch policy survived slightly longer, so the experiment leaves open whether the agents represented the source of the fault.

## Latest verified runs on hcwm-23

- [HCWM 3.45B v2](experiments/HCWM_32_314/study345b/README.md) passed 26 of 32 tests. The learner benefited from memory but missed all four early-discovery targets and lost reward on T2. [Plan](experiments/HCWM_32_314/study345b/PLAN.md) · [Tests](experiments/HCWM_32_314/study345b/confirm/tests.csv) · [Restart](experiments/HCWM_32_314/CONTINUE.md).
- [HCWM 3.45A](experiments/HCWM_32_314/study345a/README.md) measured the value of adapting to a partial change in what a diagnostic predicts. The online ideal gained 0.14086 points over a global sign rule with known regime and selective abstention. Both feasibility tests passed. [Results and replay](experiments/HCWM_32_314/study345a/RUN_LOG.md).
- [HCWM 3.44](experiments/HCWM_32_314/study344/README.md) localized a fault relative to a saved input at 78.21%. A matched external service was indistinguishable. The exact three-state comparison, all 40 fits and 16 reproduced outputs are saved. [Resume here](experiments/HCWM_32_314/CONTINUE.md).
- [HCWM 3.43](experiments/HCWM_32_314/study343/README.md) beat the exact one-bit ceiling when the price and available remedy arrived after storage. Three states suffice. All 13 output files reproduced exactly. [Resume here](experiments/HCWM_32_314/CONTINUE.md).
- [HCWM 3.42](experiments/HCWM_32_314/study342/README.md) achieved 93.03% correct targeting on an unseen combination of channels. Substituting the state from the opposite fault reduced this to 6.97%. A one-bit alternative reached 93.00%. Independent Level 9 remains unverified. [Restart and verify](experiments/HCWM_32_314/CONTINUE.md).
- [HCWM 3.41](experiments/HCWM_32_314/study341/README.md) missed both private-channel criteria. [3.41B](experiments/HCWM_32_314/study341b/README.md) showed that delaying information about the next route improved targeting at a cost of 0.918 points.
- [HCWM 3.40A](experiments/HCWM_32_314/study340a/README.md) bounded the achievable gain from tracking failure type at 0.162 points in the primary setting. The planned gate skipped 3.40B. [Earlier studies through 3.39](experiments/HCWM_32_314/README.md).
- [HCWM 3.31](experiments/HCWM_32_314/study331/README.md) found within-lifetime adaptation after an unannounced change in feedback. Identification recovered from 66.27% to 90.03% after six informative observations. The primary intervention choices did not outperform a simpler adaptive rule.
- [HCWM 3.30](experiments/HCWM_32_314/study330/README.md) replicated 86.28% identification in the familiar setting and found 62.60% when switch rates were exchanged. [Restart and verify the saved runs](experiments/HCWM_32_314/CONTINUE.md).
- [HCWM 3.29](experiments/HCWM_32_314/study329/README.md) learned to identify the active controller from ordinary action prediction. Its recurrent state affected behavior. Independent reflective self-modelling remains unresolved.
- [HCWM 3.25–3.28](experiments/HCWM_32_314/README.md) tested information, historical scores, evolutionary pressure and the effect of supervision.

- [HCWM 3.24](experiments/HCWM_32_314/study324/README.md) removed supplied maps. Performance fell to chance when controllers ranked interventions in opposite directions.
- [HCWM 3.23](experiments/HCWM_32_314/study323/README.md) reached 90.31% matched controller identification. A simple counter achieved 94.98%.
- [HCWM 3.22](experiments/HCWM_32_314/study322/README.md) preserved a failed reliability test.
- [Parallel counterfactual experiments](experiments/HCWM_counterfactual/README.md) distinguish current preferences from anticipation and compare a passive observer.
- [HCWM 2.3 follow-up](experiments/HCWM_23/adjusted/README.md) tested 96 refits. A better ranking did not establish longer survival.

## Reproduction

Each folder preserves an independent experiment with its original results. Read its README and run commands from inside that directory. Use a fresh working copy because scripts may overwrite the included outputs. For 2.1, use Linux with g++, Python 3, NumPy, pandas and Matplotlib.

```bash
cd experiments/HCWM_21
bash run.sh
```

## Experiments

- [Early Hebbian simulation](experiments/hebbian_world.py)
- [Hebbian learning with randomized actions](experiments/HebbianStudy/README.md)
- [HCWM 0.3 — Learning sensory categories and choosing routes](experiments/HCWM_03/README.md)
- [HCWM 0.4 | Selection on associative memory](experiments/HCWM_04/README.md)
- [Evolution of a synaptic update | HCWM 0.5](experiments/HCWM_05/README.md)
- [Integrated causal model test](experiments/IntegratedTest/README.md)
- [HCWM 0.7 — sensory discovery by motor exploration](experiments/HCWM_07/README.md)
- [HCWM 0.8 | External variables](experiments/HCWM_08/README.md)
- [HCWM 0.9 | Sensory gaps and object persistence](experiments/HCWM_09/README.md)
- [HCWM 1.0 | Does predictive learning preserve moving identities?](experiments/HCWM_10/README.md)
- [HCWM 1.1 | Which mechanisms preserve moving appearances?](experiments/HCWM_11/README.md)
- [HCWM 1.2 | What did experience actually teach?](experiments/HCWM_12/README.md)
- [HCWM 1.3 | Survival selection and hidden motion](experiments/HCWM_13/README.md)
- [HCWM 1.4 | When does learning pay?](experiments/HCWM_14/README.md)
- [HCWM 1.5 | Can one outcome change a choice about another food?](experiments/HCWM_15/README.md)
- [HCWM 1.6 | Hidden processes and local learning](experiments/HCWM_16/README.md)
- [HCWM 1.7 | Temporal structure, motor signals and hidden sources](experiments/HCWM_17/README.md)
- [HCWM 1.8 | When does costly information seeking evolve?](experiments/HCWM_18/README.md)
- [HCWM 1.9 | Does experience change when to inspect?](experiments/HCWM_19/README.md)
- [HCWM 2.0 | Monitoring mistakes on an unfamiliar task](experiments/HCWM_20/README.md)
- [HCWM 2.1 | Can an agent tell a change in itself from a change outside?](experiments/HCWM_21/README.md)
- [HCWM 2.2 | Can an agent locate a fault from how its errors look?](experiments/HCWM_22/README.md)
- [HCWM 2.2A | Can a shortcut pass the passive fault test?](experiments/HCWM_22A/README.md)
- [HCWM 2.3 | When should a recurrent predictor add a signal?](experiments/HCWM_23/README.md)
- [HCWM 2.6–3.1 archive and 3.2R–3.30 | Does the agent use hidden information about its own computation?](experiments/HCWM_32_314/README.md)

An external review of 0.x to 2.1, which motivated 2.2, is in [REVIEW.md](REVIEW.md).

## Research reports

- [Emergence of internal causal world models](research/emergence.pdf)
- [Systematic review of biological neural networks](research/systematic-review.pdf)
- [Learning object identity, transformations and dynamics](research/object-learning.md)

The reports provide context for these computational experiments. Simulation results alone cannot establish how living organisms learn.
