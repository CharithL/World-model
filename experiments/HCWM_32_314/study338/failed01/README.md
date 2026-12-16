# First attempt | Aggregation failed after 40 completed seed evaluations

The [source checkpoint](https://github.com/CharithL/World-model/commit/1c7c24fa6487cde06e42ac403552bd1d5e03352d) was verified before execution. The exact calculation passed and fixed the threshold at .010316166848754946. All 40 sets of raw seed files were written. During aggregation pandas interpreted the literal panel name `null` as a missing value. The early grouped panels and stages omit that condition. Contrast extraction then stopped with `KeyError: 'null'`. These partial tables must not be used for conclusions.

The [log](run.log) preserves the exception. The eight seed archives store all 200 original seed files. The first digit is the tens digit of the seed and the final range gives the units digits. The summary archive contains all eight other partial outputs. Together with the log these restore every one of the 209 files checked by [raw.sha256](raw.sha256). Extraction and a recursive comparison against the first run passed. Hashes of the stored archives appear in [archive.sha256](archive.sha256).

From study338/failed01 use the following commands with a fresh directory.

```bash
set -eu
sha256sum -c archive.sha256
mkdir restored
for file in *.tar.gz; do tar -xzf "$file" -C restored; done
cp run.log restored/
(cd restored && sha256sum -c ../raw.sha256)
```

If this is the latest commit, verify the remote failure record first. Preserve this directory. Set `keep_default_na=False` when reading seed CSVs, hash the correction and publish it before running. Keep the plan, learning code, seeds and criteria fixed. Compare all 200 raw seed files with this record before reporting the corrected results.
