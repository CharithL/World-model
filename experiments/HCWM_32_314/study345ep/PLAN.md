# HCWM 3.45E-P | Where did the learned switch occur?

Parent dd2eccab49a184864b4d4adf6b2c295300bfacd5. This is an exploratory diagnostic on every frozen E-O predictor. No fitting, search over networks or fresh replication. The .23 result motivated this analysis and cannot be presented as independent evidence.

## Exact prediction

On the distinct-item panel, the old query action c and the training item's old action d are different. The initial margin for c is a, the training margin for d is b, the target is t and learning rate is h. If t=c, the reader remains correct for c. If t differs from c and d, action t wins when h>a. If t=d, the target wins when h(1−b)>a. No third action can win. With a and b in {.2, .7} only .20 and .25 can be transition points between .10 and .50. Both possible switch types fit the same training-rate transition from .15 to .30.

## Panels and readouts

Use the original 16 archived parameter sets, original held permutations and profile combinations, without changing any weights. Cross the held E-O test panel with rates .10 through .50 by .01, excluding ties .20 and .25. Score both the neural network and archived nearest-rate table. Compare the switch equation with the actual matrix update. Record all seed-level counts for each rate. Classify wrong actions as late (repeated an old action after a true switch), premature (chose a distinct training target before a switch) or other. On each history with a true transition, record the first rate where the neural predictor chooses the target. Measure mean signed displacement relative to the first non-tied grid rate with a true switch. Count missing crossings and reversals. The latter checks whether this first crossing is a useful summary. Retain the decomposition at .23 separately for each seed.

## Prespecified descriptive checks

1. Restore all 16 archived networks and match original .23 and .40 scores, changed and stable accuracy, and table accuracy to 1e-12.
2. Reproduce 100% neural accuracy at each training rate on all held panels.
3. The analytic rule must match every actual update.
4. The three error categories exhaust errors at every rate.
5. At least 90% of pooled .23 errors are late switches.
6. At least 90% of pooled .23 errors involve a .20 crossing.
7. At least 95% of eligible histories have a single monotone transition on the grid.
8. For at least 12 seeds, the first mean neural crossing for the .20 family is delayed by at least .01 relative to the first true grid crossing.
9. For at least 12 seeds, the first mean neural crossing for the .25 family is early by at least .01.
10. Every neural state and table remains unchanged, as verified by a second source hash check.

If checks 1–4 or 10 fail, investigate implementation and archive validity before drawing conclusions. If 5–8 pass, test continuous rate and margin variation on fresh networks, with a fixed-discrete comparator, generic arithmetic, a fitted relational alternative and blinded continuous tests. If crossings are nonmonotone or off-target errors dominate, diagnose representation and optimization instead. Avoid treating a generic transfer improvement as a Level 8 result. Verify sources before running, outputs before replay, and record both outcomes.
