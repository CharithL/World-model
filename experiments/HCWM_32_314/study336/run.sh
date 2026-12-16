#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
out=${1:-study336/results}
mkdir "$out"
run_study() {
    sha256sum -c study336/protocol.sha256
    echo 'Exact value of selecting checks by reliability, before learning'
    python -m study336.audit "$out"
    echo 'Audit passed. Fit and test independent seeds, including transfer and symmetric controls'
    seq 0 39 | xargs -P "${JOBS:-5}" -n1 python -m study336.evaluate "$out"
    echo 'Aggregate seed contrasts'
    python -m study336.report "$out"
    echo 'Complete'
}
run_study 2>&1 | tee "$out/run.log"
(cd "$out" && find . -type f ! -name outputs.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > outputs.sha256)
