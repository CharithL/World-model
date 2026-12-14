set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -O3 -std=c++17 -fPIC -shared sim.cpp -o sim.so
python evolve.py
python assay.py
python summary.py
python follow.py
g++ -O3 -std=c++17 -fPIC -shared variable.cpp -o variable.so
python followup.py
python check.py
