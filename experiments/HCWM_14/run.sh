set -eu
mkdir -p runs
g++ -std=c++17 -O3 main.cpp -o simulation
seq 0 23 | xargs -P 7 -n 1 ./simulation
python analysis.py
python extra.py
g++ -std=c++17 -O3 lag.cpp -o lag
seq 0 23 | xargs -P 7 -n 1 ./lag
python report.py
python control.py
g++ -std=c++17 -O3 now.cpp -o now
seq 0 23 | xargs -P 7 -n 1 ./now
python figure.py
