# HCWM 3.20 run log

## Attempt 1 · c0d4cccfbfa49e1feb299b2844bb52a905f597d3

The code and note were verified on main before execution. The generator and training scripts ran. Python stopped on an IndentationError in evaluate.py at line 39 before scoring. A removed unused helper had left an orphaned return statement. No test scores were generated. Temporary weights were discarded by the runner.

## Correction before attempt 2

Remove that single line and refresh the hash manifest. Replay the full run with identical seeds, data, model definitions, controls and thresholds. Keep the original PLAN.md unchanged.

## Attempt 2 and replay · bdbc4375df8d97c5a6b65d1f9fae189ddf0d21f9

Verified the corrected files on GitHub, then compiled the Python sources and reran the complete protocol. All twenty clean-feedback criteria passed. Repeated in a separate directory from the committed sources with three workers. All six analysis CSV files and checkpoint.zip matched the recorded SHA-256 hashes. No data, thresholds or modeling choices changed after seeing scores.
