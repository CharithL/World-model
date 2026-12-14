import pandas as pd,numpy as np
d=pd.read_csv('horizon.csv')
v=pd.read_csv('runs.csv')
s=v[v['mode']=='snapshot'].reset_index(drop=True)
assert np.array_equal(d[['seed','gap','eligible','moved']],s[['seed','gap','eligible','moved']])
w=np.random.default_rng(44).integers(120,size=(5000,120))
for p in [d,s]:
 p['correct']=p.binding*p.eligible
print(d.groupby('gap').sum().eval('correct/eligible'))
print(d.groupby('gap').sum().eval('correct_moved/moved'))
for y,n in [('correct','eligible'),('correct_moved','moved')]:
 a=d.query('gap==12');b=s.query('gap==12')
 for t in [a[y],a[y]-b[y]]:
    print(y,t.sum()/a[n].sum(),np.percentile(t.values[w].sum(1)/a[n].values[w].sum(1),[2.5,97.5]))
print(pd.read_csv('bounded.csv').groupby(['mode','gap']).binding.mean().unstack())
