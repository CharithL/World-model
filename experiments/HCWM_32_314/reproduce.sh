#!/usr/bin/env bash
# Run in a disposable clone. Seed-level results and model files are regenerated in place.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p results weights
if [ ! -f base/contrast/net.hpp ]; then python unpack.py; fi
for plan in commitment*.sha256; do sha256sum -c "$plan"; done
bash baseline.sh | tee results/baseline.txt
bash generate.sh
for stage in early utility agency; do bash batch.sh "$stage"; done
bash newdata.sh
bash batch.sh collision
bash auditdata.sh
bash batch.sh audit
bash invertdata.sh
bash batch.sh invert
bash matchdata.sh
bash batch.sh matched
python summarize.py early utility agency collision audit invert matched
python check.py
