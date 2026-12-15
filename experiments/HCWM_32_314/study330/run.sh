#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
if [ ! -f base/contrast/main/31124.bin ]; then python unpack.py; fi
sha256sum -c study330/protocol.sha256
out=${1:-study330/results}
mkdir "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -I. -std=gnu++17 -O3 -ffast-math -march=native -mprefer-vector-width=512 study330/episodes.cpp -o "$tmp/episodes"
export HCWM_TMP="$tmp"
seq 31101 31124 | xargs -P "${JOBS:-4}" -I% sh -c '"$HCWM_TMP/episodes" % "$HCWM_TMP/%.trace" > "$HCWM_TMP/%.raw"'
python study330/study.py "$tmp" "$out"
(cd "$out" && sha256sum channels.csv scores.csv summary.csv criteria.csv > outputs.sha256)
