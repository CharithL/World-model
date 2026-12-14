set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p finalruns
g++ -O3 -march=native -std=c++17 evolve.cpp -o evolveMasked
seq 0 23 | xargs -P 7 -n1 ./evolveMasked
python study.py
python checks.py
python summary.py
