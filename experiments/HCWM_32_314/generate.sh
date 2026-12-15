set -eu
mkdir -p cache
g++ -O3 -march=native -ffast-math -mprefer-vector-width=512 -std=gnu++17 generate.cpp -o generate
seq 31101 31124 | xargs -P 6 -I% sh -c './generate % > cache/%.raw'
