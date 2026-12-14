set -eu
mkdir -p runs
for part in sim audit; do
 g++ -std=c++17 -O3 "$part.cpp" -o "$part"
 seq 0 23 | xargs -P 7 -n 1 "./$part"
done
python summary.py
g++ -O3 -std=c++17 adaptive.cpp -o adaptive
seq 0 23 | xargs -P 7 -n 1 ./adaptive
python follow.py
python transfer.py
g++ -O3 -std=c++17 shift.cpp -o shift
seq 0 23 | xargs -P 7 -n 1 ./shift
python figure.py
