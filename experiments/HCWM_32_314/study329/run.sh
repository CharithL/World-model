#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
if [ ! -f base/contrast/main/31124.bin ]; then python unpack.py; fi
sha256sum -c study329/protocol.sha256
out=${1:-study329/results}
mkdir "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -I. -std=gnu++17 -O3 -ffast-math -march=native -mprefer-vector-width=512 study329/episodes.cpp -o "$tmp/episodes"
export HCWM_TMP="$tmp"
seq 31101 31124 | xargs -P "${JOBS:-4}" -I% sh -c '"$HCWM_TMP/episodes" % "$HCWM_TMP/%.trace" > "$HCWM_TMP/%.raw"'
python study329/study.py "$tmp" data
seq 0 3 | xargs -P "${JOBS:-4}" -n1 python study329/study.py "$tmp"
python study329/study.py "$tmp" report "$out"
(cd "$out" && sha256sum audit.csv channels.csv scores.csv summary.csv criteria.csv models.zip > outputs.sha256)
