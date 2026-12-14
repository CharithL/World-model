# HCWM 2.2 plan (written before any run)

Purpose: repair the identifiability problem in HCWM 2.1. There, the input fault and the retention fault differed only in which remedy worked, so "knowing where the fault is" and "knowing which action pays" could not be separated.

Change 1, observable signatures. Each trial has a visible retention delay d in {0,1,2,3}. An input fault flips the signal with probability .40 at every delay. A retention fault flips it with probability 0, .267, .533, .80 at delays 0-3 (same mean, .40). Both states keep a 3% background flip. The fault site can therefore be inferred from the delay pattern of errors after plain acceptance, without trying any remedy.

Change 2, ecology that pays for discrimination. Correct +.6, error -3.5, remedy .8, start energy 20, cap 96 steps. Accepting is best when healthy and when the retention fault meets delay 0; the matching remedy is best otherwise; the wrong remedy is never best. States: healthy, input fault, retention fault; start uniform, switch with probability .05 per step.

Change 3, larger search. 96 genomes, 24 parents, 150 generations, 12 lifetimes each, 16 recurrent units, 24 seeds, 3 arms on shared scenes. Top 8 of the final population by separate validation lifetimes go to testing.

Arms. 0 full: recurrence plus per-action outcome traces (as 2.1). 1 signature: arm 0 plus supplied per-delay error traces on accept trials (tests whether this structure must be given). 2 bandit: per-action traces and last-step inputs, no recurrence.

Primary outcome. Passive signature test: 12 forced acceptances with identical delays and identical error counts (4) in two branches; retention branch errors sit on the longest delays, input branch errors are placed at random. Then 0 or 3 delay-0 successes, then the first free choice at delay 3. Score +1 matching remedy, -1 opposite, 0 accept, averaged over branches (as 2.1). Remedy-outcome rules such as stay/switch score exactly 0 here by construction, so a positive score requires use of the error-by-delay signature.

Secondary. Lifespans (normal, held-out fault strength x.75, traces disabled, recurrent state wiped every step), behaviour rates (remedy use when healthy, matching remedy when a remedy is needed), and the same passive test with the recurrent state wiped. Baselines: oracle with state access, Bayesian ideal observer from outcomes (knows the generative model), cycle-on-error heuristic, stay/switch from 2.1, always accept/resample/rehearse.

Statistics: 20,000-resample percentile intervals over the 24 seed means. Everything except the primary contrast is exploratory and unadjusted.

Not claimed: a concept of self or world. A positive result would only show that an evolved controller can infer where a fault sits from how its errors depend on delay.
