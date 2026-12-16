# HCWM 3.42 | Does the learned state change a decision on a new route?

Prospective follow-up to the [3.41B timing diagnosis](https://github.com/CharithL/World-model/commit/f91e86b33bcb25ba5523cbefd3bde3753301c864). The earlier 3.41 private-channel failures stand. Test functional transfer and intervention separately from whether a simpler model suffices.

## Two changes the scorer must handle

Use 40 new fits, streams 3420000 through 3420039. Each gets 131,072 exploratory single-bit copy episodes using the [3.41 physical laws and calibration](../study341/PLAN.md). Fitting sees only routes reusing neither channel, memory alone or the relay alone, sampled uniformly. Every both-reused count must be zero. The terminal task C is **three-bit parity**. Before the first test outcome the agent must choose whether to spend .025 token on an eight-bit test, knowing that all four routes are now equally likely. Only then is the route shown. Protection costs .05. The primary transfer population consists of all episodes using **both** channels, including skips. Publish the complete four-route average as well. Every fit is evaluated by exact integration. There is no C feedback, active fault label or subsequent goal available for further learning.

As before, fit the leading weighted singular direction on single-bit outcome tables and a scalar per record. Each row now has only nine observed route-action entries. Extrapolate the missing outcome row as memory-only plus relay-only minus neither, separately for each action, then clip predictions to [0,1]. This supplied additivity rule is a strong assumption. It is appropriate here because at most one component is faulty. No route-specific response for the missing combination is learned. The terminal parity computation is supplied. No parity observations or task-specific value rescaling are given to the planner.

## Feasibility before fitting

Use exact parity laws with the late acquisition order. Require a helpful selective port, positive net opportunity over ideal no-test of more than one point over all routes and more than five points on the novel route. Require the ideal's correct protection over 75% at both locations on the novel route. The alias must skip. Set the practical margin to half of the ideal novel-route opportunity before fitting. One point equals .01 token. The first goal ends the episode, so there is no additional future learning payoff.

## Intervention and alternatives

- Settle the recipient's port and charge its normal cost. Hold its location, available observation, route, decoder and payoff law fixed. Replace **only** its learned scalar with one from the same fit at the same port, independently drawn conditional on the same or opposite fault location. The evaluator uses location to choose donors. The policy never sees it. Integrate every recipient–donor pair. Verify that the substituted scalar drives the corresponding decoder output for each pair, and that the same-location donor preserves aggregate scores to 1e−12. Also clamp the centered scalar to zero.
- Require matching expectations from passive application of the same fitted readout to identical records, including costs. For the alias, both buttons pass through both stages. Keep the learned purchases.
- Compare against the uncompressed empirical table on the same records, with the same additivity assumption. Include a **one-bit** threshold rule. For each button fit splits at 1 through 8 mismatches into low and high groups, pool observed counts on each side, smooth each payoff by one-half per binary outcome, and choose the split and button giving the best average estimated return across the four routes after costs. Skip is also available. The same extrapolation applies. No latent supervision or location labels are used.
- Include the exact ideal and optimal skip. Average over faults equally, preserving the directional results separately.

## Criteria and limits

Use one-sided paired t tests at .05 across 40 independent fit means with nominal two-sided 95% intervals. Exact zero-variance contrasts use strict inequality. Gate seven secondaries on primary success and apply Holm within the family. Primary is intact net advantage over optimal skip on the novel route above the registered half-opportunity. Two secondary tests require correct targeting above 75% separately for each location. Test same-location minus opposite-location donor net return above the same margin. Four further tests require positive net advantages of intact over zero clamp, alias, direct table and one-bit rule respectively. Functional transfer and causal readout require the primary, both targeting tests, donor, clamp and alias tests, invariants and replay. Superiority to each simpler alternative is separate. A failed comparison cannot establish equality. Even complete functional success cannot identify the semantics of this scalar or independent discovery of a self/world distinction. The architecture forces the scalar to be the sole evidence path after purchase.

## Restart

On hcwm-23 verify the GitHub tree before any test as in [WORKFLOW.md](../WORKFLOW.md). From experiments/HCWM_32_314 with pinned requirements, check `sha256sum -c study342/protocol.sha256`, then `bash study342/run.sh study342/results`. Retain failures and push and verify all outputs before an independent replay in a separate directory. Record the result and stop this four-stage program for review.
