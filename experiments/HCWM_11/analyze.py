import pandas as pd,numpy as np
from itertools import combinations
df=pd.concat([pd.read_csv(f+'.csv') for f in ['runs','extra','center']])
assert len(df)==120*16*4+60*4*4 and not df.duplicated(['seed','gap','mode']).any()
assert df.notna().all().all()
for c in ['eligible','contacts','moved']:
 assert df.groupby(['seed','gap'])[c].nunique().max()==1
rows=[]
for sample,x in df.groupby(df.seed>=700):
 tag='followup' if sample else 'main'
 for gap,d in x.groupby('gap'):
    r=np.random.default_rng(628)
    n=d.seed.nunique()
    idx=r.integers(n,size=(5000,n))
    def ci(name,metric,v,w):
        est=lambda p:(p*w).sum()/w.sum()
        b=(v*w)[idx].sum(1)/w[idx].sum(1)
        rows.append([tag,gap,name,metric,w.sum(),est(v),*np.percentile(b,[2.5,97.5])])
    for metric,key in [('binding','eligible'),('moved_score','moved'),('prefer_bounce','contacts'),('mse',None)]:
        w=d.groupby('seed')[key].first().values if key else np.ones(n)
        if not w.sum():continue
        d=d.copy()
        d['moved_score']=d.correct_moved/d.moved.clip(lower=1)
        u=d.pivot(index='seed',columns='mode',values=metric)
        for m in u:
            ci(m,metric,u[m].values,w)
            if 'pass_'+m in u:ci(m+' minus pass',metric,(u[m]-u['pass_'+m]).values,w)
            if m!='base':ci(m+' minus base',metric,(u[m]-u.base).values,w)
        if not sample:
            for j in range(1,4):
                for letters in combinations('TRH',j):
                    v=sum(u[m]*np.prod([1 if c in m else -1 for c in letters]) for m in ['base','T','R','H','TR','TH','RH','TRH'])/4
                    ci('factor '+''.join(letters),metric,v.values,w)
a=pd.DataFrame(rows,columns=['study','gap','method','metric','n','mean','low','high'])
a.to_csv('summary.csv',index=False)
print(a.query('metric=="binding" and ~method.str.contains(" ")',engine='python').pivot(index=['study','method'],columns='gap',values='mean').round(4))
print(a.query('gap==12 and ((metric=="binding" and method in ["base","bp","bp144","TRH","frozen","center","TCH"]) or (metric=="prefer_bounce" and method.str.endswith("minus pass")) or (metric=="moved_score" and method in ["bp","bp144","base","snapshot"]))',engine='python').round(5).to_string(index=False))
print(pd.read_csv('activity.csv').groupby('mode').mean())
