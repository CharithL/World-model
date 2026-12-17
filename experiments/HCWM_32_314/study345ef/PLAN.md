# HCWM 3.45E-F | Is causal source identity measurable?

**Prospective exact feasibility audit** · Parent `e950d9a046adeae30dd8c51604f8250eaef12f40` · [Reproduction](README.md)

## Question

E-E learned content-dependent repair, but an ordinary factorized model and literal copy rule were perfect. Can a task make the causal identity of a representation matter while holding its passive statistics fixed? Before training another learner, quantify whether passive evidence is insufficient and whether a controlled intervention has positive value.

## Matched sources

W, X and Y are independently uniform four-valued symbols. A hidden fair bit C selects X or Y as the operative memory connected to a downstream reader. The other source is an external shadow. C has no effect on the joint distribution of W, X or Y. Before any intervention the reader output is hidden. Therefore every passive observation has the same likelihood under C=0 and C=1, the posterior remains one half and optimal source classification is chance.

The final action is keep, overwrite X with W, or overwrite Y with W. An overwrite costs c in {1/4, 3/4} token. Reward is one token if the operative source equals W after the action, less the write cost. There is no option to overwrite both. Enumerate all 4×4×4×2 states and both source identities with exact rational arithmetic.

The passive optimum maximizes expected reward under the one-half posterior. The oracle knows C. A content-only rule keeps whenever either source matches W. If neither matches, it writes X at cost 1/4 and keeps at cost 3/4. This fixed comparator has access to all content and equality signals while ignoring causal identity.

## Controlled perturbation

A probe temporarily changes one nominated source, reports whether the connected reader changed, then restores the source before the final action. The change bit equals one exactly when the probed source is operative. One probe therefore identifies C. Probing X and probing Y carry symmetric information. The interface, restoration and readout are supplied.

For probe prices 0, 1/64, 1/32, 1/16, 1/8, 1/4 and 1/2 token, compare the passive optimum with the oracle expected value less the price. Probe only when the latter is strictly larger, so ties favor no probe. Also report always-probe value. This is an exact one-step decision calculation. It does not model learning, noise, imperfect intervention or representation ownership.

## Locked checks

1. Passive likelihoods are identical under both sources.
2. Passive source classification equals 50%.
3. One perturbation identifies the source perfectly.
4. Passive repair regret is at least 3/16 token.
5. At probe cost 1/16, intervention improves reward by at least 3/16 token.
6. At cost 1/8, the optimal policy probes exactly 9/16 states.
7. Contingent probing weakly beats always probing at every registered price.
8. The content-only rule has positive regret.
9. X and Y probes are symmetric.
10. A generic probe-and-update rule reaches the active optimum.

All checks are deterministic identities or exact inequalities over the finite design. They are not independent statistical evidence. Checks 1–8 establish feasibility for a later learner. Checks 9–10 state the strongest limitation. Success can demonstrate causal source discovery, while a generic causal rule can reproduce it. The task does not establish that the operative source is represented as self.

Publish and verify this source before execution. Preserve every result, publish and verify before replay, then record the exact replay and decide whether a neural E-G is justified.
