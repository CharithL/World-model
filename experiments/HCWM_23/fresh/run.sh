#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum -c inputs.sha256
(cd results && sha256sum -c outputs.sha256)
out="${1:-fresh/replay}"
mkdir "$out"
export PYTHONPATH="$PWD" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
sed '/^int main(/,$d' ../HCWM_22/sim.cpp > "$work/policies.hpp"
sed '/^int main(/,$d' ../HCWM_22A/audit.cpp > "$work/histories.hpp"
"${CXX:-g++}" -O2 -std=c++17 -Wall -Wextra -I"$work" scenes.cpp -o "$work/scenes"
python3 fresh/rollout.py "$work" "$out" "${JOBS:-4}"
(cd "$out" && sha256sum *.csv > outputs.sha256)
