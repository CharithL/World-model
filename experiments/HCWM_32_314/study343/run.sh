set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c study343/protocol.sha256
(cd study343/bounds && sha256sum --quiet -c outputs.sha256)
python -m study343.learn "$1"
