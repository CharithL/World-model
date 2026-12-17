# HCWM 3.45E-C | Choosing a source for each question rescued neural transfer

**13 of 14 criteria passed.** The learned routing policy averaged **99.80%** reader accuracy on unseen combinations. The joint network trained on the same trials with the same initial parameters averaged **4.20%**. The fitted reward table achieved **100%**. This establishes a useful way to train this circuit. It leaves the stronger Level 8 interpretation unresolved.

[Protocol](PLAN.md) · [All decisions](results/gates.csv) · [Routes and validation losses](results/routes.csv) · [Scores by seed](results/scores.csv) · [Replay and restart](RUN_LOG.md)

## What changed

The same question can require different evidence. For a world question, the learner could select just the world. For a reader question, it could select just the two channels it had discovered. We gave it the option to encode these sources separately before the question arrived. We then asked it to choose among the options using observed button payoffs.

Across 32 new seeds, the learner selected W for world and the discovered pair for both readers every time. **The tie rule mattered on every seed.** For each cue, both the correct smaller source and the joint source predicted all validation rewards perfectly. The prescribed preference for smaller sources selected the separate routes. The data rejected the wrong small source but could not reject the joint source on validation. The experiment therefore demonstrates the benefit of a supplied preference for simpler sources in this task.

## Paired evaluation

Percentages are means over seeds 100–131. These use fresh fits for both the joint and routed networks. [Descriptive statistics](results/summary.csv)

| Policy | Held-out reader | All reader | World | Tracks memory edit | Reader changes after a world edit |
|---|---:|---:|---:|---:|---:|
| Joint throughout | 4.20 | 76.05 | 98.00 | 52.10 | 47.90 |
| Learned routes throughout | **99.80** | **99.80** | **100.00** | **99.61** | **0.00** |
| Rotated routes | 50.00 | 62.50 | 25.00 | 50.00 | 35.55 |
| Joint training, route only at test | 62.79 | 62.79 | 100.00 | 40.82 | 0.00 |
| Routed training, mix only at test | 29.69 | 48.22 | 75.15 | 22.22 | 73.02 |
| Fitted reward table | 100.00 | 100.00 | 100.00 | 100.00 | 0.00 |
| Copy A for both readers | 50.00 | 50.00 | 100.00 | 50.00 | 0.00 |

The joint network reached 100% on familiar combinations. Its 4.20% held-out result repeats the earlier 5.96% failure on different seeds. The main comparison within this study is a gain of **95.61 percentage points**. Output differences use unrounded values.

* **Training with separate routes mattered.** Applying the learned routes only after joint training gave 62.79% held-out accuracy. This intervention eliminates world leakage by construction. Accurate memory decoding required more than blocking interference at test.
* **Keeping those routes active mattered too.** Restoring the joint input at test lowered the routed network to 29.69%. This changes the activation distribution, limiting conclusions about mechanism.
* **One seed still had errors.** Seed 120 scored 93.75% across readers and 87.50% for B. Its answers changed on 8.33% of rekeyed queries even though content was held fixed. The other 31 routed networks were perfect on the crossed reader panel. We retained all seeds and weights.
* **The strongest simple control remained perfect.** The fitted table learned the needed behavior from scalar feedback. It also passed the causal probes. A raw copy of reader A was insufficient because B uses a different output mapping.

## Decisions and limitations

Registered criteria 1–10 passed, meeting the narrow transfer target. Both training and test intervention criteria 11–12 passed. In 31/32 seeds the routed network was within two percentage points of the fitted table, meeting criterion 13. Criterion 14 failed on every seed. A five-point advantage was impossible against the perfect table. Each interval in [gates.csv](results/gates.csv) concerns the fraction of seeds meeting a criterion. The family correction applies to these 14 tests only.

The cue arrives after encoding. Choosing routing masks hides the world entirely from reader questions and memory entirely from world questions. Zero cross-task leakage follows mechanically once those masks are selected. This study did not teach the agent to create the masks, notice that a memory was false, decide when to repair it or recognize that the source belonged to itself. A trained reader can still be modeled as an external device with the same input-output law.

## Most useful next test

Require an action that sometimes needs both sources, including a memory that was never true. Vary the cost of overwriting a memory and the consequences for downstream readers. Keep decisions separate from the scoring probes. Compare a learned relational policy with compare-and-copy, fitted rewards and reader-conditioned controls given the same information. First check whether any candidate task can actually distinguish the proposed explanation from those controls.
