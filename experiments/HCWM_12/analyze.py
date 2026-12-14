import numpy as np,pandas as pd
from scipy.stats import ttest_rel
d=pd.read_csv('motion.csv');c=pd.read_csv('composition.csv')
assert len(d)==1800 and len(c)==500
rng=np.random.default_rng(93)
ix=rng.integers(100,size=(10000,100))
out=[]
for frame,key in [(d.query('gap==8'),'T4'),(c,'nrmse'),(d.query('gap==8'),'accuracy'),(d.query('gap==8'),'reverse_error'),(d.query('gap==8'),'continue_to_stop')]:
    a=frame.pivot(index='seed',columns='mode',values=key)
    v=(a.B-a.C).to_numpy()
    out.append([key,v.mean(),*np.percentile(v[ix].mean(1),[.5,99.5]),ttest_rel(a.B,a.C).pvalue])
t=pd.DataFrame(out,columns=['metric','B-C','lo99','hi99','p_unadjusted']);print(t);t.to_csv('contrasts.csv',index=False)
print(pd.read_csv('conflict.csv').mean());print(pd.read_csv('bg.csv').mean())
m=d.groupby(['mode','gap']).mean();m.to_csv('averages.csv')
print(m.loc[('B',8)])
print(c.groupby('mode').mean())
assert np.allclose(d.query('mode=="A"').accuracy,d.query('mode=="D"').accuracy)
