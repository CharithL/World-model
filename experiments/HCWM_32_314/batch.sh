set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
seq 31101 31124 | xargs -P "${JOBS:-6}" -n1 python "$1.py"
