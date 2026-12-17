#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c sources.sha256
python3 -u sweep.py "$1"
sha256sum -c sources.sha256
(cd "$1" && sha256sum -c manifest.sha256)
