#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
if [ ! -f weights/31124_invert_direct.npz ] || [ ! -f base/contrast/net.hpp ]; then python unpack.py; fi
sha256sum -c study318/protocol.sha256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -I. -std=gnu++17 -O3 -ffast-math -march=native -mprefer-vector-width=512 study318/paired.cpp -o "$tmp/paired"
export HCWM_TMP="$tmp"
seq 31101 31124 | xargs -P "${JOBS:-4}" -I% sh -c '"$HCWM_TMP/paired" % > "$HCWM_TMP/%.raw"'
export PYTHONPATH=.
seq 31101 31124 | xargs -P "${JOBS:-4}" -n1 python study318/calibrate.py "$tmp"
PYTHONPATH=. python study318/evaluate.py "$tmp"
