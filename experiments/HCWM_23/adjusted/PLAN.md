# HCWM 2.3 follow-up | Does error prediction improve survival?

The earlier shuffled control exposed bias in a count statistic. Repeat screening on new data, give each rule one refit and use identical validation and deployment budgets. Keep the 32 published shared cores. Use fresh simulation seeds 123000000 + 1000i, one independent set per core. Never pool these runs with the original study.

## Signals and rules

X completes the joint delay code with A on half the draws and otherwise carries an independent uniform value. Its competitor E is the number of mistakes in the preceding 12 steps capped at three. Update it from actual actions during deployment. Six other channels are noise. In the null panel replace X with pure noise. Shuffle E within each half and A,B context in an additional ranking-only control. Each rule sees the same 8,192 query histories split in half.

Compare the original count score, the original signed residual, frequency-adjusted counts and frequency-adjusted residuals. Adjusted scores estimate category means relative to their observed context mean with eight pseudo-observations at that mean, center by observed frequencies and correlate with second-half outcomes centered within context. Include a stronger tabular comparator that first subtracts a training-half risk estimated from the clipped tally. This comparator knows the summary used for E and is diagnostic. All rules use one highest-ranked candidate, regardless of score. No rule can fall back to a second stream. Cache identical refits. Require independent mean validation log-loss gain above both 0.001 and three standard errors as in 2.3. Excluding the earlier screening threshold isolates ranking under a common budget. Report rejected refits as well.

## Judgement

Primary contrast is deployed life of adjusted residuals minus adjusted counts on the X plus E panel. Require a positive lower 95% paired t bound across 32 sets, more X selections, and at most one null admission by adjusted residuals. Also report the same contrast against the tally-aware comparator. Claim a specific gain over both only if both lower bounds exceed zero. Other comparisons are descriptive. Report null admissions, shuffled E choices, test loss and survival on 1,024 shared lives per set (cap 96). Choice of X alone does not establish useful deployment. This finite simulator cannot establish reflection or discovery of self. The tally is supplied only to the extra comparator. Run from HCWM_23 with 'JOBS=4 bash adjusted/run.sh adjusted/results' into a fresh directory.
