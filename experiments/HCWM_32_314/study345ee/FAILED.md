# HCWM 3.45E-E | Preserved first execution failure

Source checkpoint `8011d20a930bc35089ba99cc5af297cdcaaa91c6` was verified before execution. The source hashes and finite-difference gradient check passed. Eighteen parallel seed workers wrote their parameter files before the driver received a reporting exception from seed 200.

The failure occurred in `tag(slots)`. `slots` is a NumPy array and the expression `if mask` has no scalar truth value. This function had already worked for tuple masks. The failure happened while constructing the descriptive selection row, after the seed's parameters were exported. No selection table, score table, criterion or scientific decision was produced.

[Console log](failed/first.log) · [Partial manifest](failed/partial.sha256) · [Partial parameters](failed/weights/)

All 18 available parameter files are preserved. Their seeds are 200–217. They are incomplete outputs and must not be pooled with a corrected run. The correction should replace the ambiguous truth test with a length test, publish and verify a new source checkpoint, then run all 32 seeds in a new directory. Keep this failed record permanently.
