set -eu
mkdir -p fresh
# use a second RNG for a common intervention schedule, independent sensory histories
python - <<'PY'
from pathlib import Path
src=Path('generate.cpp').read_text().replace('Env env(seed+', 'Env env(57000000+atoi(argv[2])*9000000+seed+').replace('RNG g(seed+', 'RNG g(300000000+seed+')
Path('fresh/generator.cpp').write_text(src)
PY
g++ -I. -O3 -march=native -ffast-math -mprefer-vector-width=512 -std=gnu++17 fresh/generator.cpp -o fresh/gen
seq 31101 31124 | xargs -P 6 -I% sh -c 'fresh/gen % 0 > fresh/%.raw; fresh/gen % 1 > fresh/%b.raw'
