set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p runs
python extra.py
for part in evolve audit clone;do
 g++ -O3 -std=c++17 "$part.cpp" -o "$part"
 seq 0 23|xargs -P 7 -n 1 "./$part"
done
python analyze.py
python report.py
python transfer.py
g++ -O3 -std=c++17 appearance.cpp -o appearance
seq 0 23|xargs -P 7 -n 1 ./appearance
python verify.py
