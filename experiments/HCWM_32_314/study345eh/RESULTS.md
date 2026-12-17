# HCWM 3.45E-H | Persistent-source feasibility failed

**No grid cell satisfied the prospectively registered qualification rule.** Four of ten checks passed and six failed. The registered decision is `STOP_BEFORE_NEURAL_EI`. Level 8 remains unresolved.

[Protocol](PLAN.md) · [All decisions](results/checks.csv) · [Full grid](results/grid.csv) · [Replay](RUN_LOG.md)

## Closest cell

The closest admissible-probe cell used hazard 1/8 and probe price 1/8. Its exact active controller probed on 18.58% of trials and gained 0.02363 token per step over no probing and 0.02815 over always probing. It gained only 0.02034 over the memoryless controller, below the frozen 0.03 threshold.

The grid exposed a tradeoff. Low hazards allowed an unprobed Bayesian controller to learn the persistent source from ordinary selected-action rewards. High hazards made source memory less valuable. Cheap probes were used too often, while expensive probes were rarely used. No registered condition occupied the required middle ground on every criterion.

## Interpretation

This negative result prevents an uninformative neural run. In the registered task, persistence plus exact selected-action feedback did not create enough simultaneous value over all three simple controls. It does not show that persistent causal beliefs cannot be learned. It shows that this particular observation and payoff structure cannot support the registered E-I claim.

The exact Bayesian tracker remains a sufficient simple explanation. Even if a recurrent learner matched it, that result would establish learned change-point tracking inside a supplied architecture, not an independently acquired model of a fallible internal representation.

## Next informative question

A genuinely new study could prospectively test delayed or aggregated outcome feedback, so ordinary repair rewards do not identify the source immediately. That requires a new feasibility analysis and new frozen thresholds. It must retain an exact Bayesian tracker, a last-probe controller, a memoryless policy and an external-source control. The failed E-H thresholds must not be relaxed or retroactively re-scored.
