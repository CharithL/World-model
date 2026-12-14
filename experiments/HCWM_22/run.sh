set -eu
# Main run (150 generations) and exploratory follow-up (600 generations). About 3 minutes on 4 cores.
g++ -O3 -std=c++17 sim.cpp -o sim
g++ -O3 -std=c++17 -DGENS=600 sim.cpp -o sim600
mkdir -p runs runs600
seq 0 23 | xargs -P 4 -I{} sh -c './sim {} > runs/{}.csv'
seq 0 23 | xargs -P 4 -I{} sh -c './sim600 {} > runs600/{}.csv'
python3 report.py runs > /dev/null
python3 report.py runs600 _600 > /dev/null
