set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python study.py
python critical.py
python transfer.py
python recurrent.py
python analyze.py
python validate.py
