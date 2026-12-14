import numpy as np,pandas as pd
cols="job niche rep gen method env world retention gate fast mix explore reward loss_rate mae".split()
df=pd.concat([pd.read_csv(f'line{i}.csv',names=cols) for i in range(36)])
v=df[df.env==-1].copy()
v[['niche','rep','gen','reward','loss_rate']].rename(columns={'reward':'selected_mean','loss_rate':'neutral_mean'}).to_csv('progress.csv',index=False)
d=df[df.env>=0].copy()
assert len(d)==36*7*5*180 and d.reward.abs().max()<=1
d.to_csv('test.csv.gz',index=False)
a=d.groupby(['niche','env','method'])[['reward','loss_rate','mae']].mean()
a.to_csv('means.csv')
print(a.reward.unstack().round(4).to_string())
g=d[d.method=='selected'].drop_duplicates('job')
g.iloc[:,[1,2,7,8,9,10,11]].to_csv('genes.csv',index=False)
print(g.groupby('niche')[cols[7:12]].mean())
print(v[v.gen.isin([0,59])].groupby(['niche','gen']).reward.mean())
rng=np.random.default_rng(147)
r=rng.integers(12,size=(5000,12));w=rng.integers(180,size=(5000,180))
out=[]
for i in range(3):
 b=d[(d.niche==i)&(d.env.isin([i] if i!=2 else [0,1]))].groupby(['rep','world','method']).reward.mean().unstack()
 for c in b:
    if c=='selected':continue
    z=(b.selected-b[c]).values.reshape(12,180)
    boot=z[r].mean(1)[np.arange(len(w))[:,None],w].mean(1)
    out.append([i,c,z.mean(),*np.percentile(boot,[2.5,97.5]),(z.mean(1)>0).sum()])
res=pd.DataFrame(out,columns=['niche','control','difference','low','high','wins'])
print(res.round(5).to_string(index=False));res.to_csv('paired.csv',index=False)
