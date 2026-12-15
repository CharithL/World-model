#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
out=${1:-study332/results}
mkdir "$out"
mkdir "$out/bodies"
tmp=$(mktemp -d "$PWD/.work332.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
export HCWM_TMP="$tmp" HCWM_OUT="$out"
if [ ! -f base/contrast/main/31124.bin ]; then python unpack.py; fi
run_study() {
    sha256sum -c study331/protocol.sha256
    sha256sum -c study332/protocol.sha256
    echo 'Building frozen body generator and evaluation simulator'
    flags=(-std=gnu++17 -O3 -ffast-math -march=native -mprefer-vector-width=512)
    g++ "${flags[@]}" original/contrast/train.cpp -o "$tmp/train"
    g++ -I. "${flags[@]}" study332/simulate.cpp -o "$tmp/simulate"
    echo 'Generating only validation and transfer bodies'
    seq 31201 31216 | xargs -P "${JOBS:-7}" -n1 sh -ec '
        "$HCWM_TMP/train" "$1" 22000 "$HCWM_OUT/bodies/$1.bin" mix > "$HCWM_OUT/bodies/$1.train"
    ' worker
    echo 'Drawing paired histories and interventions'
    python -m study332.world slots | xargs -P "${JOBS:-7}" -n3 sh -ec '
        weights=base/contrast/main
        if [ "$3" -gt 31200 ]; then weights="$HCWM_OUT/bodies"; fi
        "$HCWM_TMP/simulate" "$1" "$weights/$3.bin" "$HCWM_TMP/$2.history" "$HCWM_TMP/$2.query"
    ' worker
    echo 'Screening eligibility and saving random draws'
    seq 0 15 | xargs -P "${EVAL_JOBS:-3}" -n1 python -m study332.evaluate "$tmp" "$out" screen
    echo 'Validation only'
    python -m study332.evaluate "$tmp" "$out" calibrate
    echo 'Frozen evaluation'
    { seq 0 7; seq 12 15; } | xargs -P "${EVAL_JOBS:-3}" -n1 python -m study332.evaluate "$tmp" "$out" evaluate
    python -m study332.report "$out"
    echo 'Complete'
}
run_study 2>&1 | tee "$out/run.log"
(cd "$out" && find . -type f ! -name outputs.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > outputs.sha256)
