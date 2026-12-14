import numpy as np,pandas as pd
d=pd.read_csv('binary.csv')
assert len(d)==400
d['recovered']=d.agreement>=.95
d['joint']=d.recovered & (d.parents_exact==1)
print(d.groupby([d.seed//100,'condition'])[['extra','recovered','joint']].sum())
print(d.query("seed>=200 and condition=='missing'").groupby('has_parents')[['recovered','joint','pair_mae','zero_mae']].agg(['mean','sum']).to_string())
t=pd.read_csv('temporal.csv')
assert len(t)==600
print(t.groupby(['condition','method']).mean().round(4).to_string())
print(t.query('condition=="same"').groupby('true_count').fraction.mean())
print('total recovered same',sum(t.query('condition=="same"').eval('true_count*fraction')))
