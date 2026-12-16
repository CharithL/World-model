# HCWM 3.41B | Does the order of information explain the private-channel failures?

This is a new diagnostic prompted by the [failed 3.41 targeting tests](https://github.com/CharithL/World-model/commit/b19124e634f88b01c50b8ca40270155774a86d4c). It leaves those decisions unchanged. Compare the original order with one in which the next task's route is disclosed after the learner has committed to skip or buy a check. The route is always available before terminal protection. No fee reductions, extra observations, forced purchases or changes to terminal actions. Withholding the future route could improve fault targeting at the expense of total reward. No claim of a better policy in the old world follows.

## Design

Use the locked [3.41 setup](../study341/PLAN.md) and [implementation](../study341/experiment.py). Each of 40 independent fits gets 131,072 random exploratory single-bit episodes using new streams 3415000 to 3415039. The early and late policies share every fitted parameter, record, per-route readout, task and payoff law within seed. The early policy knows its reuse mask before deciding whether to pay .025 token. The late policy must first average each port's expected value across the four equiprobable routes, keeping the option to choose the action for the resulting observation and revealed route. The first two-bit parity choice costs .05 per protection. No training on parity. Scores integrate all future route, fault and observation possibilities. The same cost is charged to an observer of the chosen transcript. Include a late direct payoff table, alias with no memory bypass, and optimal no-purchase benchmark.

Before generating new data, compute the B gain of the best late policy over ideal skip and set half that gain as the practical margin. Require the paid gain above .01 token in A and B, zero optional gain under alias, and above 75% correct targeting by the ideal late policy in **each of eight** route-by-location cells for both tasks. Output all cell values, including the early ideal. Stop on failed feasibility. Every episode ends after the one goal. The purchase is valued for the next decision only.

## Tests fixed before the new fits

Use the unchanged paired fit-level one-sided t tests at .05, nominal two-sided 95% intervals and Holm correction across nine gated secondaries. The primary is the late net gain over ideal skip above the preflight margin. Four secondaries require above 75% correct actions for memory or relay, shared or private, averaging over the other component. Two require private-case improvement over the original order separately for each location. Test late net superiority to alias and to the direct table. Also test the predicted **early** advantage in net score over late. Exact agreement with the same-record observer is mandatory. The timing diagnosis requires the primary, all four targeting and both private improvement tests, superiority to alias and exact replay. The two other comparisons stand alone.

If supported, use the late order in a separate 3.42 causal transfer test on unseen route combinations. A positive outcome here cannot repair the original failure, distinguish a self-model from generic component tracking or establish spontaneous metacognition. If the timing diagnosis fails, report the limitation without changing fees or thresholds.

## Restart

Check [WORKFLOW.md](../WORKFLOW.md) and verify the source tree on hcwm-23 before any test. From experiments/HCWM_32_314 with pinned requirements use `sha256sum -c study341b/protocol.sha256` and `bash study341b/run.sh study341b/results` into a fresh directory. Preserve all attempts and verify the published results before clean replay.
