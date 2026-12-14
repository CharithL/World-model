from assay import *
r=np.random.default_rng(42)
idx=r.integers(24,size=(20000,24))
data=[]
for gap,m in [(3,1),(3,0),(6,1)]:
 for s in range(24):
  x,f,v,_=scenes(s,gap,m)
  start=x[:,3,0];move=x[:,4:,2].sum(1)
  assert ((start+v*gap-move)%9==f).all()
  data.append([s,gap,m,(start[2048:]==f[2048:]).mean(),np.mean(f[2048:]==0)])
b=pd.DataFrame(data,columns='seed gap moving last constant'.split());print(b.groupby(['gap','moving']).mean())
b.to_csv('baselines.csv',index=False)
d=pd.read_csv('follow.csv').groupby(['arm','seed']).mean()
rows=[]
for l,r1,u,v in [('original','original','regular','regular_reset'),('original','original','regular','irregular'),('variable','variable','irregular','irregular_reset'),('variable','fixed','irregular','irregular'),('variable','disabled','irregular','irregular'),('variable','founder','irregular','irregular'),('variable','founder','location','location'),('variable','neutral','location','location')]:
 z=(d.loc[l,u].values-d.loc[r1,v].values)
 rows.append([l,r1,u,v,z.mean(),*np.percentile(z[idx].mean(1),[2.5,97.5])])
df=pd.DataFrame(rows,columns='left right first second difference lo hi'.split());print(df.to_string());df.to_csv('follow_contrasts.csv',index=False)
