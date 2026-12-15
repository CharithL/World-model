#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
if [ ! -f base/contrast/main/31124.bin ]; then python unpack.py; fi
sha256sum -c study324/protocol.sha256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -I. -std=gnu++17 -O3 -ffast-math -march=native -mprefer-vector-width=512 study324/episodes.cpp -o "$tmp/episodes"
export HCWM_TMP="$tmp"
seq 31101 31124 | xargs -P "${JOBS:-4}" -I% sh -c '"$HCWM_TMP/episodes" % > "$HCWM_TMP/%.raw"'
python study324/study.py "$tmp"
(cd study324 && sha256sum pairs.csv summary.csv criteria.csv weights.npz > outputs.sha256)
