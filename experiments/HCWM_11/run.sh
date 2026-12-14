set -eu
export OPENBLAS_NUM_THREADS=1
for f in verify sim extra diagnostic bounded analyze horizon compare order plot; do python "$f.py"; done
