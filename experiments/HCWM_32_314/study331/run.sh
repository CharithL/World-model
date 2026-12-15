#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
out=${1:-study331/results}
mkdir "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HCWM_TMP="$tmp"
run_study() {
    if [ ! -f base/contrast/main/31124.bin ]; then python unpack.py; fi
    sha256sum -c study331/protocol.sha256
    g++ -I. -std=gnu++17 -O3 -ffast-math -march=native -mprefer-vector-width=512 study331/episodes.cpp -o "$tmp/episodes"
    seq 31101 31124 | xargs -P "${JOBS:-4}" -I% sh -c '"$HCWM_TMP/episodes" % "$HCWM_TMP/%.trace" > "$HCWM_TMP/%.raw"'
    python -m study331.train "$tmp"
    seq 0 3 | xargs -P "${JOBS:-4}" -n1 python -m study331.train "$tmp" "$out"
    seq 4 11 | xargs -P "${EVAL_JOBS:-2}" -n1 python -m study331.evaluate "$tmp" "$out"
    python -m study331.report "$out"
}
run_study 2>&1 | tee "$out/run.log"
(cd "$out" && sha256sum audit.csv tracker{0..3}.npz loss{0..3}.txt channels.csv choices.csv recovery.csv paired.csv summary.csv criteria.csv run.log > outputs.sha256)
