import numpy as np,pandas as pd
x=pd.read_csv('runs.csv')
assert len(x)==2400 and np.isfinite(x.values[:,3:].astype(float)).all()
idx=np.random.default_rng(41).integers(120,size=(4000,120))
def stats(a,b):
 def f(m):return (a[m].sum(1)/b[m].sum(1))
 if b.sum()==0:return [np.nan]*3
 return [a.sum()/b.sum(),*np.percentile(f(idx),[2.5,97.5])]
out=[]
for (gap,m),df in x.groupby(['gap','mode']):
 for field,weight in [('binding','eligible'),('foil','eligible'),('prefer_bounce','contacts'),('correct_moved','moved'),('mse',None)]:
    b=df[weight].to_numpy() if weight else np.ones(len(df))
    a=df[field].to_numpy()
    if field!='correct_moved':a=a*b
    out.append([gap,m,field,b.sum(),*stats(a,b)])
for gap in [0,2,6,12]:
    p=x[(x.gap==gap)&(x['mode']=='plastic')]
    for m in ['fixed','static','pass_train','snapshot']:
        q=x[(x.gap==gap)&(x['mode']==m)]
        for field,weight in [('binding','eligible'),('prefer_bounce','contacts')]:
            b=p[weight].to_numpy()
            out.append([gap,'plastic - '+m,field,b.sum(),*stats((p[field].to_numpy()-q[field].to_numpy())*b,b)])
r=pd.DataFrame(out,columns=['gap','mode','metric','n','mean','lo','hi'])
r.to_csv('results.csv',index=False)
print(r[~r['mode'].str.contains(' - ')].pivot(index=['gap','mode'],columns='metric',values='mean').round(4))
print(r.query('gap>0 and ((metric=="binding" and mode in ["plastic","plastic - fixed"]) or (metric=="prefer_bounce" and mode=="plastic - pass_train"))').round(5).to_string(index=False))
