set -eu
mkdir -p runs
for part in sim test;do
 g++ -std=c++17 -O3 "$part.cpp" -o "$part"
 seq 0 23 | xargs -P 7 -n 1 "./$part"
done
python analysis.py
g++ -std=c++17 -O3 lateral.cpp -o lateral
seq 0 23 | xargs -P 7 -n 1 ./lateral
python followup.py
g++ -std=c++17 -O3 shortcut.cpp -o shortcut
./shortcut > shortcut.csv
python chart.py
