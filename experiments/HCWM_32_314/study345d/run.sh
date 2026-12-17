#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_DYNAMIC=false PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
sha256sum -c sources.sha256
key=$(sha256sum sources.sha256 | cut -d' ' -f1)
verify() {
    (cd "$1"
     [[ $(cat input.sha256) == "$key" ]]
     sha256sum -c manifest.sha256 >/dev/null
     if [[ -d batches ]]; then (cd batches && sha256sum -c ../raw.sha256 >/dev/null); fi
     sha256sum manifest.sha256)
}
case "$1" in
compare)
    [[ $2 == /* && $3 == /* && $(realpath "$2") != "$(realpath "$3")" ]]
    verify "$2"; verify "$3"; cmp "$2/manifest.sha256" "$3/manifest.sha256"
    echo "Verified independent directories. All output hashes match."
    exit;;
rescore)
    [[ $2 == /* && $3 == /* && ! -e "$3" ]]
    verify "$2"
    mkdir -p "$3"
    cp -R "$2/records" "$3/"
    python3 score.py "$3"
    for f in summary.csv groups.csv learning.csv forks.csv tests.csv raw.sha256; do cmp "$2/$f" "$3/$f"; done
    echo "All decompressed records and summaries match."
    exit;;
check)
    out=$(mktemp -d)
    trap 'rm -f "$out/engine" "$out/checks.txt"; rmdir "$out"' EXIT;;
run)
    [[ $2 == /* && $3 =~ ^[1-9][0-9]*$ ]]
    out=$(realpath -m "$2")
    if [[ -e $out ]]; then
        [[ -f $out/input.sha256 && $(cat "$out/input.sha256") == "$key" ]]
        if [[ -f $out/manifest.sha256 ]]; then verify "$out"; exit; fi
    else
        mkdir -p "$out"
        echo "$key" > "$out/input.sha256"
    fi
    mkdir -p "$out/batches" "$out/records";;
*) echo "check | run /absolute/output workers | compare /absolute/a /absolute/b | rescore /absolute/run /absolute/fresh"; exit 2;;
esac
g++ -std=c++17 -O3 -fopenmp -ffp-contract=off -Wall -Wextra -Werror study.cpp -o "$out/engine"
{ "$out/engine" verify; python3 score.py verify; } | tee "$out/checks.txt"
if [[ $1 == check ]]; then exit; fi
for ((i=0;i<1024;i+=64)); do
    printf -v prefix 'part%04d' "$i"
    f="$out/batches/$prefix"
    if [[ -e $f.sha256 ]]; then
        (cd "$out"; sha256sum -c "batches/$prefix.sha256" >/dev/null)
        continue
    fi
    echo "Lineages $i to $((i+63))"
    "$out/engine" "$i" 64 "$3" "$f"
    [[ $(wc -l < "$f.csv") == 5697 && $(wc -l < "$f.history.csv") == 1537 ]]
    (cd "$out"; sha256sum "batches/$prefix.csv" "batches/$prefix.history.csv" > "batches/$prefix.tmp"; mv "batches/$prefix.tmp" "batches/$prefix.sha256")
done
python3 score.py pack "$out"/batches/*.csv
python3 score.py "$out"
(cd "$out"
 sha256sum input.sha256 checks.txt raw.sha256 *.csv records/*.xz > manifest.tmp
 mv manifest.tmp manifest.sha256)
verify "$out"
