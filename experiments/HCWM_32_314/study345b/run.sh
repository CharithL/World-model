#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C OMP_DYNAMIC=false OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
stage=$1
out=$(realpath -m "$2")
threads=${3:-8}
parent=${4:-/dev/null}
if [[ $stage != pilot ]]; then parent=$(realpath "$parent"); fi
sha256sum --check sources.sha256
mkdir -p "$out"
cd "$out"
mkdir -p batches
cd - >/dev/null
if [[ ! -f "$out/inputs" ]]; then
    { sha256sum sources.sha256; if [[ $stage != pilot ]]; then sha256sum "$parent" | cut -d' ' -f1; fi; echo "$stage"; } > "$out/inputs"
fi
{ sha256sum sources.sha256; if [[ $stage != pilot ]]; then sha256sum "$parent" | cut -d' ' -f1; fi; echo "$stage"; } | cmp - "$out/inputs"
g++ -std=c++17 -O3 -fopenmp -ffp-contract=off -Wall -Wextra study.cpp -o "$out/engine"
case "$stage" in
pilot)
    python3 check.py "$out" | tee "$out/math.txt"
    "$out/engine" verify | tee "$out/checks.txt"
    p=1; last=8; n=256;;
dev)
    p=2; last=5; n=128;;
confirm)
    p=3; last=8; n=2048;;
*) exit 2;;
esac
for c in $(seq 0 "$last"); do
    if [[ $stage == confirm && $c -ge 6 ]]; then n=512; fi
    for ((i=0;i<n;i+=128)); do
        name="$out/batches/${c}_${i}.csv"
        if [[ ! -e $name ]]; then
            "$out/engine" "$p" "$c" "$i" 128 "$parent" "$threads" > "$name.tmp"
            test "$(wc -l < "$name.tmp")" -eq 129
            mv "$name.tmp" "$name"
        fi
    done
done
python3 analyze.py "$stage" "$out" "$parent"
(cd "$out"; sha256sum batches/*.csv > raw.sha256
find . -maxdepth 1 -type f ! -name 'engine' ! -name 'manifest.sha256' -print0 | sort -z | xargs -0 sha256sum > manifest.sha256)
echo "$stage complete"

