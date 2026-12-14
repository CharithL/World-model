import pandas as pd,numpy as np
r=pd.read_csv('runs.csv')
assert len(r)==700 and not r.duplicated(['seed','condition','method']).any()
g=r.groupby(['condition','method']).mean()
g.to_csv('summary.csv')
d=r.query('condition=="normal" and method=="delta"')
q=pd.read_csv('follow.csv')
assert set(d.seed).isdisjoint(q.seed)
for v in [d.additive_nrmse-d.nrmse,q.linear-q.quadratic]:
 print('mean paired improvement, 95% bootstrap',v.mean(),np.percentile(np.random.default_rng(0).choice(v,(5000,100)).mean(1),[2.5,97.5]))
print(r.query('condition=="missing"').eval('k-inferred').value_counts())
