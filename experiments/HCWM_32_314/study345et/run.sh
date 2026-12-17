#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
[[ "$1" = /* && ! -e "$1" ]]
sha256sum -c sources.sha256
(cd ../study345es && sha256sum -c sources.sha256 && cd results && sha256sum -c manifest.sha256)
python3 -u diagnostic.py "$1" "${JOBS:-4}"
(cd "$1" && sha256sum -c manifest.sha256)