#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 audit/report.py
pandoc --from=gfm+yaml_metadata_block --to=html5 --standalone --wrap=none --toc --toc-depth=2 --template=audit/template.html HCWM-3.45C-report.md -o HCWM-3.45C-report.html
python3 - <<'PY'
from pathlib import Path
import re
p=Path('HCWM-3.45C-report.html')
s=p.read_text()
s=s.replace('<table>', '<div class="table"><table>').replace('</table>', '</table></div>')
for k in ('PASS','FAIL'):
    s=s.replace(f'<strong>{k}</strong>',f'<strong class="{k.lower()}">{k}</strong>')
assert s.count('class="pass"')==27 and s.count('class="fail"')==8
assert s.count('<table>')==s.count('</table>') and s.count('<table>')>=10
for section in re.findall(r'href="#([^"]+)"',s):
    assert 'id="'+section+'"' in s
assert s.count('href="#')>=8 and '603bfd7ae47797657b33c7af33117c233f316cd3aaae2f177411e095dfd38f53' in s
p.write_text(s)
print('Rendered HTML and Markdown. Links and decision counts OK.',s.count('<table>'),'tables')
PY
