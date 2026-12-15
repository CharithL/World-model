"""Repack the current stage outputs for a new, explicitly chosen checkpoint."""
from pathlib import Path
import zipfile,hashlib
stages={'early':['full','pref','bet','edit'],'utility':['35*','38*','39*'],'agency':['route*'],'collision':['collision*','directions'],'audit':[],'invert':['invert*'],'matched':[]}
def pack(tag):
    paths=sorted(Path('results').glob(tag+'_*.json'))
    assert len(paths)==24
    for pat in stages[tag]:
        paths.extend(sorted(Path('weights').glob('311??_'+pat+'.npz')))
    with zipfile.ZipFile('archives/'+tag+'.zip','w',8) as z:
        for file in paths:z.write(file)
if __name__=='__main__':
    import sys
    for stage in sys.argv[1:]:pack(stage)
    with open('archives.sha256','w') as f:
        for p in sorted(Path('archives').glob('*.zip')):print(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p),file=f)
