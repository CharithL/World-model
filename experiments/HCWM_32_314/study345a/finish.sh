#!/bin/bash
# Resume the same verified executable in an existing run directory.
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
dir=$(realpath "$1")
export OMP_NUM_THREADS=$2 OMP_DYNAMIC=false OPENBLAS_NUM_THREADS=1
test -s "$dir/test.log"
test -s "$dir/benchmark.log"
test ! -e "$dir/results/outputs.sha256"
"$dir/filter" "$dir/results/kernel.dat" run "$dir/raw" | tee -a "$dir/speed.log"
python3 summarize.py "$dir/raw" "$dir/results"
xz -4c "$dir/timing/batch_100.csv" > "$dir/results/timing.csv.xz"
cp "$dir/test.log" "$dir/results/validation.txt"
(cd "$dir/results" && LC_ALL=C find . -maxdepth 1 -type f ! -name outputs.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > outputs.sha256)
