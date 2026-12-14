set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p runs
python follow.py
for part in evolve audit ancestor;do
 g++ -O3 -std=c++17 "$part.cpp" -o "$part"
 seq 0 23 | xargs -P 7 -n 1 "./$part"
done
python analyze.py
python initial.py
python matched.py
python summary.py
