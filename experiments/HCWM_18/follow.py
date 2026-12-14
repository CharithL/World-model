from pathlib import Path
import numpy as np,pandas as pd,matplotlib.pyplot as plt
names='world test life weak strong correct r1 n1 r2 n2 r3 n3 r4 n4'.split()
d=pd.concat([pd.read_csv(p,names=names).assign(seed=int(p.stem)) for p in sorted(Path('runs').glob('*.follow'))],ignore_index=True)
assert len(d)==24*3*5
d.world=d.world.map(dict(enumerate(['adaptive','fixed','sham'])))
d.test=d.test.map(dict(enumerate('normal disabled switched blocked noise'.split())))
for i in '1234':d['use'+i]=d['r'+i]/d['n'+i]
d['selectivity']=d.weak-d.strong
d.to_csv('follow.csv',index=False)
m=d.groupby(['world','test']).mean()
print(m[['life','weak','strong','correct','use1','use2','use3','use4']].round(4))
print(d.query("world=='adaptive' and test=='normal'")[['seed','life','weak','strong','use1','use4']].round(3).to_string())
for i in '1234':m['pooled'+i]=m['r'+i]/m['n'+i]
m.to_csv('follow_means.csv')
rng=np.random.default_rng(444)
def get(w='adaptive',t='normal',k='life'):return d[(d.world==w)&(d.test==t)].sort_values('seed')[k].to_numpy()
rows=[]
def ci(name,v):
 v=v[np.isfinite(v)]
 if len(v):rows.append([name,len(v),v.mean(),*np.percentile(rng.choice(v,(20000,len(v))).mean(1),[2.5,97.5])])
for w in ['fixed','sham']:
 ci('life versus '+w,get()-get(w))
 ci('selectivity versus '+w,get(k='selectivity')-get(w,k='selectivity'))
for t in ['disabled','switched','blocked','noise']:ci('life versus '+t,get()-get(t=t))
ci('late vs early',get(k='use4')-get(k='use1'))
ci('after switch',get(t='switched',k='use4')-get(t='switched',k='use3'))
out=pd.DataFrame(rows,columns='contrast n mean low high'.split())
print(out.round(3));out.to_csv('follow_intervals.csv',index=False)
g=np.stack([np.fromfile(f,np.float32).reshape(3,6,137) for f in sorted(Path('runs').glob('*.adapt'))])
np.savez_compressed('follow_genomes.npz',genomes=g)
