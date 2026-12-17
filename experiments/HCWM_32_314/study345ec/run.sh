#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 BLIS_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
sha256sum -c sources.sha256
sha256sum -c dependencies.sha256
python3 -u batch.py "$@"
(cd "$1" && sha256sum -c manifest.sha256)
