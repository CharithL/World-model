set -eu
mkdir -p matchdata
# use a second RNG for a common intervention schedule, independent sensory histories
python - <<'PY'
from pathlib import Path
src=Path('generate.cpp').read_text().replace('Env env(seed+', 'Env env(157000000+atoi(argv[2])*9000000+seed+').replace('RNG g(seed+', 'RNG g(600000000+seed+')
src=src.replace('b[l]=1.6f*(2*g.bit()-1);alt[l]+=b[l];', 'b[l]=1.f;alt[l]=-alt[l];')
Path('matchdata/generator.cpp').write_text(src)
PY
g++ -I. -O3 -march=native -ffast-math -mprefer-vector-width=512 -std=gnu++17 matchdata/generator.cpp -o matchdata/gen
seq 31101 31124 | xargs -P 6 -I% sh -c 'matchdata/gen % 0 > matchdata/%.raw; matchdata/gen % 1 > matchdata/%b.raw'
