set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p runs
for part in evolve audit scope;do
 g++ -O3 -std=c++17 "$part.cpp" -o "$part"
 seq 0 23 | xargs -P 7 -n1 "./$part"
done
python analyze.py
python report.py
