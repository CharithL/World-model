#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
out=${1:-study339/results}
mkdir "$out"
run_study() {
    sha256sum -c study339/protocol.sha256
    echo 'Exact information value of route identity before evaluation'
    python -m study339.design "$out"
    echo 'Audit passed. Compare three explanations with locked agents on fresh matched trials'
    seq 0 39 | xargs -P "${JOBS:-5}" -n1 python -m study339.evaluate "$out"
    echo 'Aggregate seed contrasts'
    python -m study339.report "$out"
    echo 'Complete'
}
run_study 2>&1 | tee "$out/run.log"
(cd "$out" && find . -type f ! -name outputs.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > outputs.sha256)
