#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c inputs.sha256
dest=${1:-results}
mkdir -p "$dest"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
sed '/^int main(/,$d' ../HCWM_22/sim.cpp > "$work/policies.hpp"
sed '/^int main(/,$d' ../HCWM_22A/audit.cpp > "$work/histories.hpp"
"${CXX:-g++}" -O2 -std=c++17 -Wall -Wextra -I"$work" scenes.cpp -o "$work/scenes"
export work
seq 0 31 | xargs -P "${JOBS:-4}" -n1 bash -c 'python3 study.py "$1" "$work/scenes" "$work" || exit 255' _
python3 report.py "$work" "$dest"
(cd "$dest" && sha256sum *.csv *.zip > outputs.sha256)
