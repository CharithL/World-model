# HCWM 3.45E-J | Self-supervised recurrent source-belief transfer

**Prospective learner screen** · Parent `6e4116bdba75e8e6c771898c2535fdec8db997e9` · [Reproduction](README.md)

## Question

E-I established that a graded source belief has decision value when repair feedback is delayed. Can a recurrent learner acquire that belief from sparse probe outcomes, transfer to unseen change hazards and causally use its recurrent state, while simpler alternatives remain explicit?

## Learning rule and streams

Train 16 independent tanh recurrent networks on fresh seeds 400–415. A 64-step stream supplies the registered hazard and the preceding trial's probe flag and signed probe result. The network predicts which source is operative now. Binary cross-entropy is charged only on trials where the source is probed. No Bayesian posterior, repair action, source age or hidden-state target is supplied. Repair reward is unavailable within the episode, matching E-I.

Training hazards are 1/128, 1/32 and 1/8. Hazards 1/64 and 1/16 are held out. Training probe rates are independently drawn per stream from 0.10, 0.25 and 0.50. Each seed uses 600 deterministic Adam updates, batch 64, horizon 64 and 12 recurrent units. Evaluation uses 4,096 fresh streams per hazard with probe probability 0.20. Seed construction is `[34510, seed, role]`; training roles are 1–600 and evaluation roles begin at 1000.

The network's predicted probability is used by a supplied one-step repair planner. This isolates belief acquisition and does not test autonomous planner construction. Every trained parameter and registered loss trace is archived.

## Comparators

- exact Bayesian last-probe-plus-age belief;
- raw last-probe bit with no hazard decay;
- finite four-step history table, which reverts to one half after four unprobed trials;
- memoryless belief one half;
- reward-only recurrence, equivalent to memoryless within the episode because reward arrives after trial 64;
- observationally matched external-service interpretation using identical streams and parameters.

The exact Bayesian comparator has zero belief error by construction and remains a sufficient simple solution. The external-service result must be numerically identical to the internal-label result. These are specificity controls, not targets to hide.

## Interventions

- invert every supplied probe-result sign while holding hazards, probe times, visible states and weights fixed;
- neutralize recurrence by resetting hidden state before every prediction;
- place states produced by opposite last-probe results into the same subsequent no-probe inputs and measure predicted-belief separation and repair-action changes.

## Frozen criteria

A seed-level performance criterion passes with at least 12 of 16 seeds unless stated otherwise.

1. Selected-hazard belief MAE ≤ 0.06.
2. Held-hazard belief MAE ≤ 0.08.
3. Selected repair regret ≤ 0.01 token per step.
4. Held repair regret ≤ 0.015.
5. Selected regret improves on memoryless by ≥ 0.03.
6. Selected regret improves on the four-step table by ≥ 0.005.
7. Selected regret improves on the raw last-probe bit by ≥ 0.005.
8. Probe-sign inversion increases selected regret by ≥ 0.01.
9. Recurrence neutralization increases selected regret by ≥ 0.01.
10. Opposite donor states differ in predicted belief by ≥ 0.20 after two no-probe steps.
11. Recurrent regret is within 0.01 of exact Bayesian on selected and held hazards.
12. Exact Bayesian regret is zero for every seed.
13. Reward-only recurrence equals memoryless within numerical tolerance for every seed.
14. External-service and internal-label metrics are byte-identical for every seed.
15. Recurrent learner exceeds the matched external service by 0.01 regret for at least 12 seeds.
16. Recurrent learner exceeds exact Bayesian by 0.01 regret for at least 12 seeds.

Criteria 15 and 16 are prespecified specificity challenges and are expected to fail unless the task contains information beyond generic change-point tracking. Do not optimize pass count or rerun seeds.

## Interpretation rule

Functional acquisition requires criteria 1–11. Level 8 is not supported unless criteria 12–16 also exclude the simpler exact and external interpretations, which this deliberately matched design may show is impossible. A functional pass with specificity failures is narrower evidence for self-supervised recurrent source tracking inside a supplied architecture.

Publish and verify all source bytes before execution. Preserve failures and partial outputs. Publish and verify first results before a fresh replay.

## Pre-run clarifications and active comparison

This section completes the previously unexecuted local draft. All sixteen original tests remain. Tests 15 and 16 are impossibility checks under the specified information set. A positive result on either triggers a bug or leakage audit. They cannot be evidence for Level 8. The two matched interpretations have the same observable law and the exact rule minimizes conditional expected regret. The design can support a narrower claim only.

For tests 1–16 the repair decision is scored before the current independent probe. Its result becomes usable on the next step. The held score averages both held hazards. All manipulations within a hazard are paired on the same streams, roles 1000–1002. The exact last-probe rule uses age 1 on the first trial after a probe. The four-step analytic rule uses ages 1–4. A second, fitted table learns source probabilities from the primary training probes with one pseudocount per outcome, indexed by training hazard and signed age within the preceding four trials (otherwise pooled). Held hazards use nearest training hazard. The reward-blind-to-probes control in test 13 propagates the symmetric prior with no within-episode information. Additionally, a second RNN with the same initialization and histories learns from randomly selected repairs. Only after each training episode are the chosen-action outcomes available. When the two source predictions for that action differ, the known payoff rule converts its reward to a training label. This is an informed delayed-reward alternative. Both networks see the same sampled streams.

The active evaluation pairs 2,048 new 64-trial episodes per seed per cell across seven policies. Cells are (hazard, price) = (1/8, 1/4), its paired X/Y swap with the latent bit complemented, (1/16, 3/16), (1/64, 5/16), (1/8, 3/16). Roles are 8001, 8001, 8002, 8003, 8004. No price enters predictor training. The supplied dynamic planner evaluates probe versus wait using the estimated belief, with linear interpolation of the exact future value on the reachable grid and clamping beyond its endpoints. It buys before repair and immediately uses the revealed source. The belief input varies by policy. Also compare E-I's fixed interval 3 at the selected cell and its memoryless optional strategy. The external service runs its own hidden state and indexed payoff calculation on identical histories. Exact active value must match E-I at the selected cell within 1e-10. The neural component learns belief, not the decision rule. Relabeling tests symmetry within the same two channels.

Additional tests require at least 12 of 16 seeds except test 20 which requires all 16.

17. Selected net reward exceeds interval 3 by at least .01 per step.
18. Paired Bayesian minus learner reward ≤ .01 in each active cell.
19. Absolute paired swap reward change ≤ .005.
20. No external-service probe, repair or payoff differences.
21. Selected net gain over the fitted history table ≥ .005.
22. Selected net gain over delayed-reward RNN ≥ .005.
23. Transplanted opposite probe states change at least 10% of all 128 repairs after two blank updates. Test 10 uses the signed positive-minus-negative belief difference.

Report all decisions separately. Seed counts are descriptive screens. The unit of replication is a training seed, not a trial. The matched external control is a structural negative control. If reward is competitive but the same tracking algorithm suffices, design a subsequent test that changes the relation between the learner's own errors and a matched external process. If utility fails badly, diagnose the gap before escalating. Confirmation requires an independent prospective test on fresh seeds.
