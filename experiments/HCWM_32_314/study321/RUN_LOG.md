# HCWM 3.21 execution record

## First attempt · 175c95ce539270f25115f1158a354e4279a8b45a

The source and note were verified on main before execution. The primary run and separate replay stopped on the first training batch. The new policy inherited a method which reshaped each candidate to 11 features, but three pooled windows require 27. Neither run reached evaluation or produced test scores.

## Correction before retry

Override the inherited method in the 3.21 policy and assert 27 features. Preserve the archived 3.20 code, data, seeds, architecture, optimization settings and decision criteria. Update the hash manifest. Publish and verify before rerunning from the beginning.

## Completed runs · dddd52fdec5a864e51ef92420460d58c9e0964a1

After GitHub verification of the correction, the primary run completed with four workers. A fresh extraction of the same source and inputs completed with JOBS=3. Both verified the input manifest and passed the paired-input and case-count checks. The five CSV files and checkpoint.zip from the separate replay passed all six SHA-256 comparisons against the primary run. Both used the same machine and seeds.

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3 and g++ 14.2.0. Compilation uses native CPU instructions. Exact equality on different hardware remains untested.
