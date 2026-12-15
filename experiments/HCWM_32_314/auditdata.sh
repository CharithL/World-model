set -eu
mkdir -p audit
# use a second RNG for a common intervention schedule, independent sensory histories
python - <<'PY'
from pathlib import Path
src=Path('generate.cpp').read_text().replace('Env env(seed+', 'Env env(87000000+atoi(argv[2])*9000000+seed+').replace('RNG g(seed+', 'RNG g(400000000+seed+')
Path('audit/generator.cpp').write_text(src)
PY
g++ -I. -O3 -march=native -ffast-math -mprefer-vector-width=512 -std=gnu++17 audit/generator.cpp -o audit/gen
seq 31101 31124 | xargs -P 6 -I% sh -c 'audit/gen % 0 > audit/%.raw; audit/gen % 1 > audit/%b.raw'
