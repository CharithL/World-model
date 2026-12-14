set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiment.py
python analysis.py
python follow.py
python chart.py
