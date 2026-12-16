set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c study344/protocol.sha256
(cd study344/bounds && sha256sum --quiet -c outputs.sha256)
python -m study344.learn "$1" "${JOBS:-5}"
