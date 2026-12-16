# HCWM 3.43 | Fit protocol after the exact gate

The [bound](PLAN.md) and its [outputs](https://github.com/CharithL/World-model/commit/620229f9fcc8d6062011c3b0dfb02b4a9635e5d0) were verified and reproduced in a second directory. All five files matched. The gate cleared before fitting. In tokens the late binary ceiling is 0.565337226210520, the optimum 0.569952661781744 and the primary margin 0.00230771778561173. The full-information program can be implemented by distinguishing 0, 1 and at least 2 mismatches. These findings informed the controls below. Publish and verify this follow-up before fitting.

## Learning and timing

Calibrate 40 independent [3.41](../study341/experiment.py) outcome tables with the [3.42](../study342/transfer.py) route restriction and the 3.43 seeds. Use 131,072 single-bit copies per fit, allowed routes neither, memory only and relay only. The selective port alternates between identities 1 and 2 by seed. No location supervision. Fit each matched external mirror by exchanging the stage names on both the route and action axes of its paired table. This exchanges which stage the isolated port tests. The mirror is an exact relabeling, so there are 40 independent samples.

On a fresh three-bit parity problem reusing both stages, choose the port from predicted average utility across the four equiprobable offers. Include skip. Each paid port costs .025. Port selection cannot depend on the actual packet or offer. Compute the scalar from the resulting record by the original weighted rank-one estimator. Supply only the scalar to the terminal decoder with fixed base and loadings. Reconstruct the missing both-route row by adding the two single-stage predictions and subtracting neither, clipped to [0,1]. Retain the original copy-task scale. Given the delayed offer, compare predicted protection success less fee with leaving the route unchanged. Break ties by first index. Backpropagation, new parity feedback and fault labels play no role in fitting. The scorer integrates every possible record, location and offer under the true parity laws.

## Paired controls

- Compare to the exact skip, optimal two-message and unrestricted policies. Independently integrate their action tables against the floating-point simulator and check agreement with the exact stage. Validate both directions, every offer and port normalization. Check early one-bit recoding of the learned action for equality.
- Keep all learned purchases and decoder parameters fixed when replacing the scalar for exactly one mismatch by its value for zero mismatches on the same port. Both have the same best late bit and the same most likely location. Other states stay intact. Recompute actions from the substituted scalar and verify the response. Separately clamp all states to zero and route both ports through both stages (alias).
- Fit a direct payoff table, plus empirical two- and three-message rules that search all contiguous count bins per port, also allowing skip. These use the same calibration counts, one-half smoothing per binary outcome per group, raw group frequencies and the same additive extrapolation. Choose the port and cuts with the best estimated average utility after fees. No true-law cutoffs or fault labels enter these three baselines. Retain each selected map. The exact binary ceiling remains the primary comparator.
- As descriptive controls, score forcing the selective port and a fixed three-message code that pools 0, 1 and 2–8 separately using fitted outcomes. The fixed code is informed by the exact solution. For diagnostics evaluate the true-law actions of the chosen port and the rate of skipped purchases. Never discard a skip, a poorly fitted seed or an unsuccessful comparison.

## Analysis and interpretation

Use paired seed means, averaging over both mirrors, both equally likely locations and four equally likely offers. Net includes all fees. One-sided paired t tests at .05 with nominal two-sided 95% intervals follow 3.41. Exact constant differences use strict inequality. First test intact net minus the true-law late binary ceiling above the fixed half-gap. Gate the following seven one-sided tests on this primary result and apply Holm across the seven.

1. Intact above ideal skip.
2. Intact above alias.
3. Intact above one-to-zero scalar substitution by more than the half-gap.
4. More than 75% of fits choose the selective port and exactly implement all four optimal actions at each of k = 0, 1 and 2. This three-record test is scored jointly within each mirror.
5. Intact above the learned two-message rule.
6. Intact above the learned three-message rule.
7. Intact above the uncompressed direct table.

For the functional claim require the primary, tests 1–4, symmetry and consistency checks plus exact replay. Report tests 5–7 separately. A failed superiority test does not establish equality. Positive performance cannot establish a continuous internal quantity, since three messages suffice. It also cannot establish self-specific understanding when a relabeled external control is matched by construction. Keep Independent Level 9 open. Stop after this study for review.

## Restart

From experiments/HCWM_32_314 on hcwm-23 verify the remote revision per [WORKFLOW](../WORKFLOW.md). With Python 3.12.16 and the [locked dependencies](../requirements.txt) run `sha256sum -c study343/protocol.sha256`, then `bash study343/run.sh study343/results` only in a fresh destination. Save every output before clean replay into study343/replay. If interrupted, distinguish the bound-only stage, this source checkpoint, unverified fit outputs and a completed run by checking [CONTINUE](../CONTINUE.md). Do not overwrite a previous attempt.
