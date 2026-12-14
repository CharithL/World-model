set -eu
export OMP_NUM_THREADS=7
for dir in . zero; do
 flag=""
 if [ "$dir" = zero ]; then flag="-DZERO"; fi
 g++ -std=c++17 -O3 -fopenmp $flag experiment.cpp -o "$dir/trial"
 (cd "$dir"; ./trial)
 if [ "$dir" = zero ]; then (cd zero; python ../analyze.py > stats.txt); else python analyze.py > stats.txt; fi
done
python check.py
