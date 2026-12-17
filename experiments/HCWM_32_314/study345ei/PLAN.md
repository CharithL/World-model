# HCWM 3.45E-I | Delayed-feedback source-belief feasibility

**Prospective deterministic audit** · Parent `8eefbfae14f3fcbcf1fed66b81724bed6dec5a74` · [Reproduction](README.md)

## Question

E-H failed because selected repair rewards often identified a persistent source without a probe. If repair outcomes are unavailable until the episode ends, is retaining a graded belief about the operative source valuable enough to justify a later learner test against strong simple controls?

## Registered model

The hidden source C is a symmetric two-state Markov chain. Hazards are 1/128, 1/64, 1/32, 1/16 and 1/8. Each trial independently draws uniform four-valued W, X and Y and a write cost of 1/4 or 3/4. The controller may pay a probe price of 1/32, 1/16, 1/8 or 1/4 to observe C exactly, then choose keep, write X or write Y. Horizon is 64 trials and initial belief is one half.

The selected repair reward contributes to the score but is withheld until after trial 64. It therefore cannot update the within-episode source belief. This delayed-feedback rule is the single substantive change from E-H. It is disclosed as a designed information restriction.

Dynamic programming uses a scalar belief b=P(C=Y), represents it to 12 decimal places and chooses both probes and repairs. Ties prefer no probe, then the lowest action index. The Markov transition follows each decision.

## Comparators

- exact controller forbidden to probe;
- memoryless controller that resets b to one half on every trial and may probe;
- controller that probes on every trial;
- best fixed-interval last-probe controller over intervals 1 through 64, plus never probing. It retains the last revealed source and uses the registered hazard to account for the probability that source is still operative, but cannot condition its probe timing on the current W, X, Y or write cost.

All comparators receive the same task equations. The fixed-interval controller is selected separately inside every hazard-price cell before comparison. Exact value ties favor the longer interval, which uses no more probes.

## Qualification and stopping rule

A cell qualifies only if the optimal belief controller gains at least 0.04 token per step over no probing, 0.03 over memoryless optional probing, 0.015 over always probing and 0.01 over the best fixed-interval controller, while probing on 5% to 50% of trials. If several qualify, maximize the smallest normalized margin over its threshold. Break ties toward lower hazard, then lower probe price.

If no cell qualifies, stop before neural E-J. Do not relax these thresholds. If a cell qualifies, E-J may use fresh seeds to compare a recurrent learner with the exact tracker, last-probe-plus-age, fitted tabular histories, reward-only recurrence and an observationally matched external service.

## Locked checks

1. At least one cell qualifies.
2–5. The selected cell meets all four value gaps.
6. Selected probe rate is 5% to 50%.
7. Selected hazard is nondegenerate.
8. Optional probing weakly beats no probing in every cell.
9. Optional probing weakly beats memoryless in every cell.
10. Some cell beats always probing by more than 0.015.
11. Some cell beats the best fixed interval by more than 0.01.
12. Exact Bayesian belief remains a sufficient simple representation.

These checks are related consequences of one model, not independent evidence. A pass would establish only that a later learning comparison is worth running. The task supplies the candidate sources, probe interface, action meanings, hazard family and delayed-feedback boundary. The same inference can describe an external service, so E-I cannot establish Level 8.

Publish and verify before execution. Archive and verify first outputs before a fresh replay.
