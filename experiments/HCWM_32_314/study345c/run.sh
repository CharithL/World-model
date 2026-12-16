#!/usr/bin/env bash
# From anywhere: bash /path/to/study345c/run.sh run ABSOLUTE_NEW_DIRECTORY 8
set -euo pipefail
export LC_ALL=C OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_DYNAMIC=false PYTHONHASHSEED=0
basedir=$(cd "$(dirname "$0")" && pwd)
usage() {
    echo "usage: bash run.sh check | run /absolute/output [workers] | compare /absolute/run /absolute/replay" >&2
    exit 2
}
[[ $# -ge 1 ]] || usage
mode=$1
cd "$basedir"
sha256sum -c sources.sha256
case "$mode" in
compare)
    [[ $# == 3 && $2 == /* && $3 == /* ]] || usage
    [[ "$(realpath "$2")" != "$(realpath "$3")" ]] || usage
    for dir in "$2" "$3"; do
        (cd "$dir"; sha256sum -c manifest.sha256 >/dev/null; sha256sum -c raw.sha256 >/dev/null)
    done
    cmp "$2/manifest.sha256" "$3/manifest.sha256"
    echo "All manifest and raw batch hashes match."
    exit 0;;
check)
    [[ $# == 1 ]] || usage
    out=$(mktemp -d)
    trap 'rm -f "$out/engine" "$out/checks.txt"; rmdir "$out" || true' EXIT;;
run)
    [[ $# -ge 2 && $# -le 3 && $2 == /* ]] || usage
    workers=${3:-8}
    [[ $workers =~ ^[1-9][0-9]*$ ]] || usage
    out=$(realpath -m "$2")
    [[ "$out" != "/" && "$out" != "$basedir" ]] || usage
    key=$(sha256sum sources.sha256 | cut -d' ' -f1)
    if [[ -e "$out" ]]; then
        [[ -f "$out/input.sha256" && $(cat "$out/input.sha256") == "$key" ]] ||
            { echo "Use an unused directory or the exact same source manifest for resume." >&2; exit 1; }
        if [[ -e "$out/manifest.sha256" ]]; then
            (cd "$out"; sha256sum -c manifest.sha256 >/dev/null; sha256sum -c raw.sha256 >/dev/null)
            echo "Existing run verified. Use a fresh directory for replay."
            exit 0
        fi
    else
        mkdir -p "$out"
        echo "$key" > "$out/input.sha256"
    fi
    mkdir -p "$out/batches";;
*) usage;;
esac
g++ -std=c++17 -O3 -fopenmp -ffp-contract=off -Wall -Wextra -Werror study.cpp -o "$out/engine"
{
    "$out/engine" verify
    python3 score.py verify
} | tee "$out/checks.txt"
if [[ $mode == check ]]; then exit 0; fi

# A digest is the completion marker for a single atomic batch.
for panel in natural probe; do
    first=0
    if [[ $panel == probe ]]; then first=5; fi
    for ((c=first;c<=8;c++)); do
        n=512
        if [[ $c -lt 6 && $panel == natural ]]; then n=2048; fi
        for ((i=0;i<n;i+=128)); do
            base="batches/${panel}_${c}_${i}"
            if [[ -f "$out/$base.sha256" ]]; then
                (cd "$out"; sha256sum -c "$base.sha256" >/dev/null)
                continue
            fi
            echo "panel=$panel cell=$c first=$i count=128"
            "$out/engine" "$panel" "$c" "$i" 128 "$workers" > "$out/$base.tmp"
            rows=129
            if [[ $panel == probe ]]; then rows=2049; fi
            [[ $(wc -l < "$out/$base.tmp") == "$rows" ]]
            mv "$out/$base.tmp" "$out/$base.csv"
            (cd "$out"; sha256sum "$base.csv" > "$base.digest"; mv "$base.digest" "$base.sha256")
        done
    done
done
python3 score.py "$out"
(
    cd "$out"
    sha256sum batches/*.csv > raw.sha256
    sha256sum input.sha256 checks.txt raw.sha256 *.csv records/*.xz > manifest.tmp
    mv manifest.tmp manifest.sha256
    sha256sum -c manifest.sha256 >/dev/null
    sha256sum manifest.sha256
)
echo "Complete. See $out/groups.csv and $out/tests.csv. Preserve every failure."
