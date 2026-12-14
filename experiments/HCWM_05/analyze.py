import csv,numpy as np,pandas as pd
rows=[r for i in range(40) for r in csv.reader(open(f'run{i}.csv'))]
def frame(t,c):
 d=pd.DataFrame([r[1:] for r in rows if r[0]==t],columns=c).astype(float)
 d.to_csv(t+'.csv',index=False);return d
p=frame('history','goal seed generation neutral accuracy interaction'.split())
t=frame('test','goal seed neutral full deleted only classic post_deleted shuffle eight noisy m8 m4 zero p4 p8'.split()+[f'g{i}' for i in range(26)])
assert len(t)==80 and len(p)==880
rng=np.random.default_rng(987); boot=rng.integers(20,size=(10000,20))
print(t.groupby(['goal','neutral']).mean().iloc[:,1:14].round(4).T)
for (s,n),d in t.groupby(['goal','neutral']):
 print(s,n,'matched sign',(d.zero*s>1e-8).sum(),'all 5',((d.iloc[:,11:16]*s)>1e-8).all(axis=1).sum(),'drop > 0.1',(d.full-d.deleted>.10).sum())
 if n==0:
  for v in [d.full,d.full-d.deleted,d.full.values-t[(t.goal==s)&(t.neutral==1)].full.values]:
   print(np.percentile(np.array(v)[boot].mean(1),[2.5,97.5]))
print(p[p.generation.isin([0,49])].groupby(['goal','neutral','generation']).mean())
