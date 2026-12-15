# 3.17 | Hidden coordinates matter. Alignment alone failed.

[Published design and code](https://github.com/CharithL/World-model/commit/e86459d696bb5e73039c54102a43d2095e42ce7a) · [Plan](PLAN.md) · [Intervals](summary.csv) · [Pairs](pairs.csv) · [Monitors](seeds.csv)

Holding behavior and public scores fixed, relabeling the familiar controller’s units reduced its monitor’s accuracy by 11.7–15.4 percentage points. All four lower interval bounds exceeded five points. The known inverse restored every choice. Matching activation traces on separate calibration data recovered 100% of coordinate assignments and restored accuracy. The score-only control was invariant.

| Task and decision | Familiar | Relabeled | Actual partner | Partner with linear alignment |
|---|---:|---:|---:|---:|
| Majority answer | 68.86% | 53.43% | 34.77% | 44.49% |
| Parity answer | 66.94% | 53.45% | 38.56% | 45.60% |
| Majority check | 63.01% | 51.34% | 45.38% | 44.44% |
| Parity check | 63.48% | 51.31% | 45.50% | 45.38% |

Across twelve independent pairs, the real alignment improved answer performance by 9.72 points [8.08, 11.36] and 7.04 points [5.73, 8.34]. Checking gains were inconclusive. All four aligned results were below chance on the specified conflicts. Removing partner hidden activity altogether was numerically better than linear alignment. The correction failed the strong criteria.

A pure coordinate change can cause damage. That intervention does not identify how much of the independent-body problem is due to coordinate mismatch. A mapping that predicts the familiar state from the partner on identical stimuli can destroy the differences that matter precisely when the bodies disagree. The monitor also receives the idle body's state and can lean on it. A useful next test would separate the active stream and learn each body's response to changes in its own coordinates. This study provides no basis for a Level 9 claim.

Run `bash study317/run.sh` from the parent directory. Verify with `(cd study317 && sha256sum -c outputs.sha256)`.
