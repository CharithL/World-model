# HCWM 3.45E-H | Feasibility of persistent causal-source belief

**Prospective dynamic-programming audit** · Parent `2cae4fcf33ebbfae54aff93fad20f04afa5e81d8` · [Reproduction](README.md)

## Question

E-G used a probe result immediately and a generic one-bit rule was perfect. Can source identity persist long enough that retaining and updating a causal belief has measurable value, while probing on every trial is wasteful?

## Model

The hidden operative source C follows a symmetric two-state Markov chain. Registered flip hazards are 1/64, 1/32, 1/16, 1/8 and 1/4 per trial. W, X and Y are independently uniform four-valued symbols on every trial. Write cost is 1/4 or 3/4. Probe prices are 1/32, 1/16, 1/8 and 1/4.

At each trial the controller starts with belief b=P(C=Y). It can probe and learn C exactly, or skip the probe. It then chooses keep, write X or write Y. The exact selected repair reward is observed. If the two source hypotheses predict different reward for that action, the reward identifies C. Otherwise the posterior stays b. The Markov transition is applied after this update.

Use a 32-trial finite horizon and initial belief one half. Dynamic programming chooses both information gathering and repair, including future information from selected-action rewards. Ties prefer no probe and then the lowest action index. Beliefs are represented to 12 decimal places; source-revealing outcomes reset exactly to h or 1−h. This numerical representation and finite horizon are design choices.

## Comparators and grid selection

For every hazard-price cell compute:

- optimal belief controller with optional probes;
- exact Bayesian controller forbidden to probe but allowed to learn from repair rewards;
- memoryless controller whose belief resets to one half every trial;
- controller that probes on every trial.

All share the exact task equations. Values and probe counts are averaged over all 128 W,X,Y,c observations per step.

A cell qualifies for later neural work when the active controller gains at least 0.03 token per step over memoryless, 0.02 over no-probe Bayesian and 0.02 over always probing, while probing on 10% to 60% of trials. If several qualify, maximize the smallest of those three gains. Break ties toward lower hazard, then lower probe cost. If none qualify, stop before neural training.

## Locked checks

1. At least one cell qualifies.
2–4. The selected cell meets all three value gaps.
5. Its probe rate is within 10% to 60%.
6. Its hazard is strictly between zero and one half.
7. Optional probing weakly beats no-probe Bayesian in every grid cell.
8. Optional probing weakly beats memoryless in every cell.
9. Some cell beats always probing by more than 0.02.
10. The exact Bayesian tracker remains a sufficient simple control.

These deterministic checks are related properties of one model. They are not independent evidence. A qualifying cell would justify E-I with fresh neural seeds. It would show value for retaining a causal belief. It would not show that the belief is a reflective self-model. The task supplies the candidate sources, probe interface, hazard family and reward model.

Publish and verify before execution. Archive and verify outputs before replay. Do not train E-I until E-H interpretation and replay are complete.
