import numpy as np,pandas as pd
from pathlib import Path
names='world test life blank visible useful correct timeout touches early late retry stop follow goodtouch branch_n'.split()
d=pd.concat([pd.read_csv(p,names=names).assign(seed=int(p.stem)) for p in sorted(Path('runs').glob('*.csv'))],ignore_index=True)
assert len(d)==24*4*9 and not d.duplicated(['seed','test','world']).any()
d=d.replace(-1,np.nan)
d['world']=d.world.map(dict(enumerate('stable variable sham drift'.split())))
d['test']=d.test.map(dict(enumerate('normal no_plastic reset blocked noise reversed switched high_cost founder'.split())))
d['selectivity']=d.blank-d.visible
d.to_csv('populations.csv',index=False)
m=d.groupby(['world','test']).mean()
m.to_csv('means.csv')
print(m.loc[(slice(None),'normal'),:].round(4).to_string())
print(m.loc[['stable','variable']].iloc[:,:9].round(4).to_string())
print(d[d.test=='normal'].groupby('world').retry.count())
g=np.stack([np.fromfile(f,np.float32).reshape(4,2,6,137) for f in sorted(Path('runs').glob('*.bin'))])
assert np.all(g[:,:,0]==g[:,0:1,0])
np.savez_compressed('genomes.npz',genomes=g)
rng=np.random.default_rng(111);rows=[]
def get(world,test='normal',k='life'):
 return d[(d.world==world)&(d.test==test)].sort_values('seed')[k].values
def ci(name,v):
 v=v[np.isfinite(v)]
 rows.append([name,len(v),v.mean(),*np.percentile(rng.choice(v,(20000,len(v))).mean(1),[2.5,97.5])])
ci('primary',get('stable',k='selectivity')-get('sham',k='selectivity'))
for world in ['stable','variable','sham','drift']:
 for k in ['life','selectivity','blank','visible','useful','retry','stop','follow','correct','goodtouch']:
  ci(world+' '+k,get(world,k=k))
 for test in ['blocked','noise','no_plastic','reset','reversed','founder','high_cost']:
  ci(world+' life vs '+test,get(world)-get(world,test))
 ci(world+' late minus early',get(world,k='late')-get(world,k='early'))
a=pd.DataFrame(rows,columns='contrast n mean lo95 hi95'.split());a.to_csv('contrasts.csv',index=False);print(a.head(37).round(4).to_string())
