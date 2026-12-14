# External review of HCWM 0.x to 2.1 (December 2026)

The reviewer read every README, compared each with its result CSVs, and spot-read the simulation code. Nothing was re-run except as part of HCWM 2.2.

## Summary

The series is run carefully and reported honestly. It has matched seeds, plasticity switched off at test, swapped action effects, oracle and hand-coded baselines, and seed-level bootstrap intervals, and its verdicts are deflationary. In each version the stated claim matches its own numbers, except 2.0 and 2.1.

A pattern runs through all of it. Wherever structure was supplied, it worked: the motor-residual rule recovered causal graphs, and the structured motor learner in 1.2 reached 83.5% against 33.9% for the passive one. Wherever structure had to emerge from evolution or local learning, decoders found nothing (1.2, 1.3, and the context test in 2.1).

## HCWM 2.1 problems

1. **Self versus world cannot be identified.** The input fault and the retention fault are mirror images, and only the remedy that pays tells them apart. The task is a three-armed restless bandit with new labels. "Tracking the cause" and "tracking the winning action" are the same by construction (`core.hpp`, `response()`). The README calls this unresolved, but no result from this design could resolve it.
2. **The held-out task barely tests anything.** The simulator computes the task, and the agent sees only a provisional sign and strength. The product task only shifts the input distribution. The same holds in 2.0.
3. **The trace decoder is circular.** The traces are averages of action times reward by definition, so decoding the branch from them at 95% is guaranteed.
4. **The ecology does not reward discrimination.** With a remedy at .56 and an error at 3.58, paying on nearly every step (99.6%) is close to rational. Stay/switch (46.1) beat the evolved agent (44.6).
5. **The evolution was small:** 32 agents, 8 parents, 72 generations, 8 units. The null context result mostly reflects search limits.

## Verdict by version

- **Early Hebbian sim:** supported, but it's a toy. The graph skeleton, the candidates and exact Bayesian scoring are supplied.
- **HebbianStudy:** supported. It recovered 100/100 graphs (MAE .009 vs .055), but only in additive, fully observed worlds with perfect interventions, and none at 256 episodes.
- **0.3:** supported within scope. Segmentation, alignment and the move set are given.
- **0.4:** supported. Selection beat the neutral control 12/12, but no setting won everywhere: the fixed-retention control won on slow reversals.
- **0.5:** supported. About 97%, and deletion drops it to chance. A plain Hebbian rule also reaches 97% on one goal.
- **IntegratedTest:** supported as an engineering demo, not as discovery. The counterfactual part is hand-coded.
- **0.7:** partly supported. The training signal is the motor command itself, and the pilot and final run changed both seeds and the update.
- **0.8:** partly supported. It uses global linear algebra rather than local learning. Recovery fell from 100% with one hidden source to 7% with four.
- **0.9:** supported as stated. Slots and assignment are supplied, so it says little about learning.
- **1.0:** supported. An honest negative: fixed random recurrence kept as much as plastic recurrence.
- **1.1:** partly supported. Exploratory, and the architectures differ in parameter count.
- **1.2:** supported. All of the gain comes from motor signals, and local recurrent learning cost 6.9 points.
- **1.3:** supported. Survival rose 46 steps, with no world model visible in decoders and plasticity irrelevant.
- **1.4:** supported. The strongest result: outcome-gated plasticity added 43 steps, 24 of 24 seeds.
- **1.5:** supported. The evolved version was at chance (50.5%), and the 91% came from a supplied rule.
- **1.6:** supported. The subspace was recovered (99.8%), and it correctly says causes are not identifiable.
- **1.7:** supported, modest. The baseline is inflated by choosing the best unit (noted in the README).
- **1.8:** narrowly supported. The knowledge was mostly inherited and leaned on a familiar cue.
- **1.9:** supported. The effect traces to competing food responses, not to a representation of error.
- **2.0:** not supported as "transfer to a new computation". The agent never computes the task, a plain count of disagreements predicted as well, and random ancestors matched the evolved agents.
- **2.1:** not supported as a test of self versus world. The negative verdict itself is fair.

All analyses are exploratory, with no multiple-comparison correction.

## Are these autonomous agents?

Only in a narrow sense.

- **No action choice:** HebbianStudy, 0.3, 0.7, 0.8 and IntegratedTest are learners with random or forced actions and batch or offline fitting.
- **Hand-coded movement:** in 0.9 to 1.2 a fixed reflex or random walk drives motion, and learning only predicts sensation.
- **Evolved controllers:** 0.4 and 1.3 to 2.2 close the loop. The agent picks one of two or three actions per step and its energy decides death. But the networks are tiny, lives are short, the simulator hard-codes action effects, the goal is the experimenter's fitness, and within a life the agent learns only a few outcome traces.

## Follow-up

HCWM 2.2 redesigns 2.1 to remove the identifiability problem, reprices the ecology and enlarges the search. See `experiments/HCWM_22/README.md`.
