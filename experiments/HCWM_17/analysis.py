import pandas as pd,numpy as np
x=pd.read_csv('units.csv');y=pd.read_csv('effects.csv')
assert len(x)==48*5*8*5 and len(y)==48*5*3*3
q=x.groupby(['seed','world','model','source']).size()
assert q.max()==1 and x[['alignment','isolation']].max().max()<=1.000001
m=x.groupby(['world','model'])[['alignment','isolation']].mean()
m.to_csv('mean_all.csv')
print(m.alignment.unstack().round(3).to_string())
t=x[x.source.isin([1,2])].groupby(['world','model','seed'])[['alignment','isolation']].mean()
print(t.groupby(['world','model']).mean().loc['tied'].round(4))
print(x[x.world=='tied'].groupby(['model','source']).alignment.mean().unstack().round(4))
print(y[y.model=='combined'].groupby(['world','lag']).mean(numeric_only=True).round(3))
r=np.random.default_rng(7000);ix=r.integers(48,size=(20000,48))
rows=[]
for world in ['tied','distinct','equal','oblique','confounded']:
 for key in ['alignment','isolation']:
  v=t.loc[world][key].unstack('model')
  for b in ['multi','shuffled','sensory','combined']:
   a=(v.combined-v[b] if b!='combined' else v[b]).values
   rows.append([world,key,b,a.mean(),*np.percentile(a[ix].mean(1),[2.5,97.5])])
z=pd.DataFrame(rows,columns='world metric comparator mean low high'.split());z.to_csv('contrasts.csv',index=False)
print(z[z.world=='tied'])
