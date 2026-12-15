#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=.
if [ ! -f weights/31124_invert_direct.npz ] || [ ! -f base/contrast/net.hpp ]; then python unpack.py; fi
sha256sum -c study319/protocol.sha256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HCWM_TMP="$tmp"
mkdir -p "$tmp"/{original,fresh}
for name in original fresh; do
  src=study316/paired.cpp
  if [ "$name" = fresh ]; then src=study319/fresh.cpp; fi
  g++ -I. -std=gnu++17 -O3 -ffast-math -march=native -mprefer-vector-width=512 "$src" -o "$tmp/paired"
  export SET="$name"
  seq 31101 31124 | xargs -P "${JOBS:-4}" -I% sh -c '"$HCWM_TMP/paired" % > "$HCWM_TMP/$SET/%.raw"'
done
seq 31101 31124 | xargs -P "${JOBS:-4}" -n1 python study319/calibrate.py "$tmp"
python study319/evaluate.py "$tmp"
