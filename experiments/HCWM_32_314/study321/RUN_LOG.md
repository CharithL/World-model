# HCWM 3.21 execution record

## First attempt · 175c95ce539270f25115f1158a354e4279a8b45a

The source and note were verified on main before execution. The primary run and separate replay stopped on the first training batch. The new policy inherited a method which reshaped each candidate to 11 features, but three pooled windows require 27. Neither run reached evaluation or produced test scores.

## Correction before retry

Override the inherited method in the 3.21 policy and assert 27 features. Preserve the archived 3.20 code, data, seeds, architecture, optimization settings and decision criteria. Update the hash manifest. Publish and verify before rerunning from the beginning.
