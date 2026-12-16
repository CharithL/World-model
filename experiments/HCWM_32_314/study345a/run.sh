#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
dir=$(realpath -m "$1")
export OMP_NUM_THREADS=$2 OMP_DYNAMIC=false OPENBLAS_NUM_THREADS=1
mkdir "$dir"
python3 exact.py "$dir/results" | tee "$dir/exact.log"
g++ -std=c++17 -O3 -fopenmp -ffp-contract=off -Wall -Wextra filter.cpp -o "$dir/filter"
"$dir/filter" "$dir/results/kernel.dat" test - | tee "$dir/test.log"
"$dir/filter" "$dir/results/kernel.dat" bench "$dir/timing" | tee "$dir/benchmark.log"
bash finish.sh "$dir" "$2"
