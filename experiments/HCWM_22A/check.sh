#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c inputs.sha256
data=${1:-results}
(cd "$data" && sha256sum -c outputs.sha256)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
sed '/^int main(/,$d' ../HCWM_22/sim.cpp > "$work/policies.hpp"
"${CXX:-g++}" -O2 -std=c++17 -Wall -Wextra -I"$work" check_life.cpp -o "$work/life"
"$work/life" > "$work/replay.csv"
python3 -B calibrate.py "$work/replay.csv" "$data"
