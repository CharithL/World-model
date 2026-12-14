import pandas as pd,numpy as np
from pathlib import Path
d=pd.concat([pd.read_csv(f,names='arm gain life accuracy inspect unaided trust'.split()).assign(seed=int(f.stem)) for f in sorted(Path('runs').glob('*.transfer'))],ignore_index=True)
d.gain=d.gain.map({0:1,9:.5,10:1.5})
d.arm=d.arm.map({0:'plastic',1:'fixed'})
e=pd.read_csv('survival.csv')
for a in ['plastic','fixed']:
 assert np.allclose(d[(d.arm==a)&(d.gain==1)].life,e[(e.arm==a)&(e.test=='normal')].life)
assert len(d)==144
print(d.groupby(['arm','gain']).mean())
d.to_csv('appearance.csv',index=False)
