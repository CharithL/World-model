#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
out=${1:-study333/results}
mkdir "$out"
run_study() {
    sha256sum -c study333/protocol.sha256
    echo 'Check sign geometry, distinguishability of disturbances, and expected value of information'
    python -m study333.experiment "$out" audit
    echo 'Audit passed. Train and evaluate independent actors and passive observers'
    seq 0 39 | xargs -P "${JOBS:-5}" -n1 python -m study333.experiment "$out"
    echo 'Aggregate paired results'
    python -m study333.report "$out"
    echo 'Complete'
}
run_study 2>&1 | tee "$out/run.log"
(cd "$out" && find . -type f ! -name outputs.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > outputs.sha256)
