#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
out=${1:-study335/results}
mkdir "$out"
run_study() {
    sha256sum -c study335/protocol.sha256
    echo 'Exact two-axis value of context and history, before learning'
    python -m study335.audit "$out"
    echo 'Audit passed. Fit and test independent seeds, including history alone'
    seq 0 39 | xargs -P "${JOBS:-5}" -n1 python -m study335.evaluate "$out"
    echo 'Aggregate seed contrasts'
    python -m study335.report "$out"
    echo 'Complete'
}
run_study 2>&1 | tee "$out/run.log"
(cd "$out" && find . -type f ! -name outputs.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > outputs.sha256)
