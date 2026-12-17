#!/usr/bin/env bash
# Invoke through bash. No file in the frozen source is changed during a run.
set -euo pipefail
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
sha256sum -c sources.sha256
case "$1" in
    run)
        [[ $# == 3 && $2 == /* && ! -e "$2" && $3 =~ ^[0-9]+$ ]]
        PYTHONHASHSEED=$3 python3 -B analyze.py "$2"
        (cd "$2"; sha256sum -c manifest.sha256)
        ;;
    compare)
        [[ $# == 3 && $2 == /* && $3 == /* && "$(realpath "$2")" != "$(realpath "$3")" ]]
        for out in "$2" "$3"; do
            (cd "$out"; sha256sum -c manifest.sha256 >/dev/null; sha256sum manifest.sha256)
        done
        cmp "$2/manifest.sha256" "$3/manifest.sha256"
        while read -r hash file; do
            [[ $hash =~ ^[0-9a-f]{64}$ && $file =~ ^[a-z_]+\.(csv|json)$ ]]
            cmp "$2/$file" "$3/$file"
            printf 'identical %s\n' "$file"
        done < "$2/manifest.sha256"
        echo 'Manifest and all listed files are byte-identical.'
        ;;
    *)
        echo 'bash run.sh run /absolute/new_directory hashseed | compare /absolute/first /absolute/replay' >&2
        exit 2
        ;;
esac
