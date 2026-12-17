# HCWM 3.45E-D | Repair decisions and the value of remembering what was false

**Eight checks passed. Two simpler alternatives matched the ideal on every case.** With a supplied planner, the frozen routed network selected the optimal action in 147,276 of 147,456 situations (99.88%). The ordinary fitted reward table made zero mistakes. The stronger Level 8 inference remains unresolved.

[Design](PLAN.md) · [All checks](results/checks.csv) · [Exact values](results/summary.csv) · [Optimal codes](results/frontier.csv) · [Replay](RUN_LOG.md)

## When a useful memory is false

Imagine two readers using the same memory. Replacing it with the current world improves the first reader by one token. The second reader is already giving a response worth 1.5 tokens that the overwrite would spoil. The edit also costs 0.25. Writing would lose 0.75 token. If the second reader gains or loses nothing instead, that same write is worth a net 0.75. Both examples have a mismatch. A controller that only knows a mismatch occurred cannot always pick correctly.

Across the full panel the optimal policy writes in 46.875% of cases. In the subset where the stored value had never been true it writes in 62.5%, preserving the false content in the remaining 37.5%. Those frequencies depend on the experiment's utility and cost distribution.

## How well did the old predictors transfer?

The experimenter supplied the two possible futures and the rule comparing their predicted payoffs. We asked the frozen networks and fitted table from [E-C](../study345ec/RESULTS.md) to predict what their readers would do. No repair policy was trained. The experiment tested these exact checkpoints, with no extrapolation to other networks.

| Decision source | Optimal choices | Mean tokens | Optimal on never-true subset |
|---|---:|---:|---:|
| Ideal observer | 100.00% | 0.867188 | 100.00% |
| Routed network | **99.88%** | **0.866435** | **99.84%** |
| Joint network | 90.24% | 0.811208 | 86.98% |
| Fitted reward table | 100.00% | 0.867188 | 100.00% |
| Two early flags and known reader map | 100.00% | 0.867188 | 100.00% |
| Repair a mismatch when cost < 1 | 84.38% | 0.750000 | 79.17% |
| Repair every mismatch | 71.88% | 0.687500 | 62.50% |
| Always keep | 53.13% | 0.500000 | 37.50% |

Routing gained 0.05523 token per case over joint prediction. Its mean loss from ideal was 0.000753 token overall and 0.001004 on the never-true subset. All 180 mistakes came from seed 120, comprising 96 harmful writes and 84 missed beneficial writes. The subset is included in the full total. [Per-seed counts](results/policies.csv) · [Cost and weight strata](results/prices.csv)

## How much memory is indispensable?

A separate calculation delayed the second reader's target, weight and write price until after encoding. The decoder knows the current and previous world symbols. The entries below give the exact minimum expected token loss compared with complete information, over all 15 partitions of the memory alphabet. A free equality flag conveys whether the stored symbol equals the current world.

| Conditions | One state | Two states | Three states | Four states |
|---|---:|---:|---:|---:|
| All, no flag | 43/384 | 3/64 | 5/192 | **0** |
| All, free equality flag | 3/64 | 5/192 | **0** | 0 |
| Known never true, either flag condition | 5/96 | **0** | 0 | 0 |

There are two separate shortcuts. If the decoder knows the memory was never true, the two world symbols eliminate two of four possible contents. One bit identifies the remaining choice. If the target is known before encoding, the hand controller can instead store two yes/no answers about whether the memory matches the world and whether it protects the second reader's goal. This second shortcut also needs the reader map at the current world. Its two flags allow up to four combinations. Timing changes the *questions* the encoder can answer.

The four-state bound concerns what must be retained given a delayed goal. A literal four-symbol copy attains that bound. The calculation does not establish how many states the networks actually used. Those predictors had access to the channels at decision time.

## Decision

Checks 1–6 established measurable information and utility gaps. Checks 7–8 established useful transfer through the supplied planner. Checks 9 and 10 failed. Both a simple goal-dependent rule and a learned first-order table were optimal. This is evidence for a functional separation of sources and a useful predictor. It still leaves open whether an agent can acquire the repair mechanism itself.

The next informative intervention is to withhold the counterfactual predictions and planner from the learner. Require learning from the consequences of the selected action, with a delayed goal, hidden changes in reader behavior and transfer to unseen combinations. Retain an equally informed first-order control, and keep the privileged planner as an upper bound.
