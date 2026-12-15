#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c inputs.sha256
dest=${1:-results}
mkdir -p "$dest"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# Exclude the entire evolutionary routine and the original driver.
sed '/^int main(/,$d' ../HCWM_22/sim.cpp > "$work/policies.hpp"
"${CXX:-g++}" -O2 -std=c++17 -Wall -Wextra -I"$work" audit.cpp -o "$work/audit"
here=$PWD
(
    cd "$dest"
    "$work/audit"
    python3 -B "$here/report.py"
    sha256sum *.csv > outputs.sha256
)
