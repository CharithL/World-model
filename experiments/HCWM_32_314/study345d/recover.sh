#!/usr/bin/env bash
# Recover from the initial pre-scoring failure using the unchanged first run.
set -euo pipefail
export LC_ALL=C OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_DYNAMIC=false PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
sha256sum -c sources.sha256
[[ $1 == /* && $2 == /* && ! -e "$2" ]]
src=$1
out=$2
(cd "$src/batches" && sha256sum -c ../raw.sha256 >/dev/null)
mkdir -p "$out"
cp -R "$src/records" "$src/checks.txt" "$out/"
sha256sum sources.sha256 | cut -d' ' -f1 > "$out/input.sha256"
python3 score.py "$out"
cmp "$src/raw.sha256" "$out/raw.sha256"
(cd "$out"
 sha256sum input.sha256 checks.txt raw.sha256 *.csv records/*.xz > manifest.tmp
 mv manifest.tmp manifest.sha256
 sha256sum -c manifest.sha256 >/dev/null
 sha256sum manifest.sha256)
