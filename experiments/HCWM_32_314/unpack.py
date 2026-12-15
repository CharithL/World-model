"""Recover baseline and all recorded models in a fresh checkout without running training."""
import hashlib,shutil,zipfile,sys
from pathlib import Path
def extract(f,dest):
    with zipfile.ZipFile(f) as z:
        for name in z.namelist():
            dst=(dest/name).resolve()
            if not dst.is_relative_to(dest.resolve()):raise ValueError(name)
            if dst.exists() and dst.read_bytes()!=z.read(name):raise ValueError(f'Local changes in {dst}. Use a fresh checkout.')
            z.extract(name,dest)
if Path("archives.sha256").exists():
    for line in Path("archives.sha256").read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
extract('archives/HCWM26-31-research.zip',Path('original'))
for src in Path('original/contrast').rglob('*'):
    if src.is_file() and (src.name in ['eval.cpp','net.hpp'] or src.parent.name=='main' and src.suffix in ['.bin','.eval','.after']):
        out=Path('base')/src.relative_to('original')
        out.parent.mkdir(parents=True,exist_ok=True)
        if out.exists() and out.read_bytes()!=src.read_bytes(): raise ValueError(out)
        shutil.copyfile(src,out)
for file in sorted(Path('archives').glob('[a-z]*.zip')):extract(file,Path('.'))
print('Recovered',len(list(Path('weights').glob('*.npz'))),'parameter files and',len(list(Path('base/contrast/main').glob('*.bin'))),'base networks.')
