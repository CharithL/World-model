# E-W | Correct forecasts and decisions did not establish mediation

**0/16 passed the full test.** [Checks and means](results/summary.json) · [Archive](results/manifest.sha256) · [Plan](PLAN.md). All 16 passed checks 1–13 and 15. All failed 14 and 16. Each unit is a paired initialization and environment. The cases and goals within each seed are dependent.

The joint learner answered all seven questions correctly on every new context and familiar excluded combination. This includes stale and never-true memory. It also passed targeted forecast transfer, removal, preservation and recovery. Mean centroid stability was 97.66% for W and 97.65% for M, with all four row scores at 100%. E-V's limit for a fixed categorical fallback need not apply to the learned readout of a continuous centroid.

Both learners made every optimal choice on the primary new contexts with zero regret. Each passed the matched quartet gate in all 16 seeds. The direct reward baseline also passed its criterion in 16/16. However, a change of state that correctly redirected forecasts did not reliably redirect choices when the observation bypass stayed fixed.

| Joint intervention, equal-seed mean on decision flips | W | M | Prior rows 0–3, range of means |
|---|---:|---:|---:|
| Projected state, forward correct | 51.14% | 49.39% | 48.96–50.72% |
| Whole state, forward correct | 51.14% | 49.39% | 48.96–50.72% |
| Bypass only, forward correct | 47.99% | 50.85% | 48.96–50.72% |
| Projected state correct in both directions | 3.29% | 0% | 0% |

The mean relative error of the memory projection was 0.15% of the true displacement. Replacing the entire state gave the same mean forward decision score as the projection for memory. Poor localization alone is an unlikely explanation. The reward-only learner also failed mediation in every seed. Neither its poor mediation nor forecast accuracy establishes that the joint policy requires modelling its own reader.

These percentages are agreement with changed choices under conflicting inputs. They do not estimate how much continuous value each path contributes. Two individually useful paths can oppose each other, and the fixed .25 cost can turn an intermediate value into the same choice in both directions. The additive readout permits a direct frozen decomposition. The learned additive recurrence has a strong interaction prior. Explicit reward queries at four goals provide information equivalent to action scores. An identical external mechanism is still observationally equivalent. No Level 8, agency or consciousness inference.
