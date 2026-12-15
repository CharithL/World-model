set -eu
mkdir -p invert
# use a second RNG for a common intervention schedule, independent sensory histories
python - <<'PY'
from pathlib import Path
src=Path('generate.cpp').read_text().replace('Env env(seed+', 'Env env(117000000+atoi(argv[2])*9000000+seed+').replace('RNG g(seed+', 'RNG g(500000000+seed+')
src=src.replace('b[l]=1.6f*(2*g.bit()-1);alt[l]+=b[l];', 'b[l]=1.f;alt[l]=-alt[l];')
Path('invert/generator.cpp').write_text(src)
PY
g++ -I. -O3 -march=native -ffast-math -mprefer-vector-width=512 -std=gnu++17 invert/generator.cpp -o invert/gen
seq 31101 31124 | xargs -P 6 -I% sh -c 'invert/gen % 0 > invert/%.raw; invert/gen % 1 > invert/%b.raw'
