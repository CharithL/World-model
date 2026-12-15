set -eu
for i in $(seq 31101 31124); do test -f "results/collision_$i.json" || echo "$i"; done | xargs -r -P 6 -n1 env OPENBLAS_NUM_THREADS=1 python collision.py
