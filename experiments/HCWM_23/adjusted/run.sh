#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum -c inputs.sha256
(cd results && sha256sum -c outputs.sha256)
sha256sum -c adjusted/protocol.sha256
export PYTHONPATH="$PWD:$PWD/fresh" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
out=${1:-adjusted/results}
mkdir "$out"
sed '/^int main(/,$d' ../HCWM_22/sim.cpp > "$tmp/policies.hpp"
sed '/^int main(/,$d' ../HCWM_22A/audit.cpp > "$tmp/histories.hpp"
g++ -O2 -std=c++17 -I"$tmp" scenes.cpp -o "$tmp/scenes"
python3 adjusted/compare.py "$tmp" "$out" "${JOBS:-4}"
(cd "$out" && sha256sum *.csv weights.zip > outputs.sha256)
