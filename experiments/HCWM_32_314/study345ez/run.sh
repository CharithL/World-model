set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c sources.sha256
(cd ../study345ey/results && sha256sum -c manifest.sha256)
python -B audit.py "$1"
(cd "$1" && sha256sum -c manifest.sha256)
