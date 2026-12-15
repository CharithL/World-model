#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=.
if [ ! -f base/contrast/main/31124.bin ] || [ ! -f base/contrast/net.hpp ]; then python unpack.py; fi
sha256sum -c study320/protocol.sha256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -I. -std=gnu++17 -O3 -ffast-math -march=native -mprefer-vector-width=512 study320/episodes.cpp -o "$tmp/episodes"
export HCWM_TMP="$tmp"
seq 31101 31108 | xargs -P "${JOBS:-4}" -I% sh -c '"$HCWM_TMP/episodes" % > "$HCWM_TMP/%.raw"'
python study320/data.py "$tmp"
seq 0 3 | xargs -P "${JOBS:-4}" -n1 python study320/train.py "$tmp"
seq 31109 31124 | xargs -P "${JOBS:-4}" -I% sh -c '"$HCWM_TMP/episodes" % > "$HCWM_TMP/%.raw"'
python study320/evaluate.py "$tmp"
