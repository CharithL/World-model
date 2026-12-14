import numpy as np,pandas as pd
from generate import make
x=np.fromfile('worlds.bin',dtype=np.uint8).reshape(600,512,14)
assert np.array_equal(x[420],make(420))
assert x[:,:,:8].max()<10 and x[:,:,8:12].max()==2
d=pd.read_csv('test.csv.gz')
assert not d.duplicated(['job','method','env','world']).any()
assert set(d.world)==set(range(420,600))
assert (d.groupby(['job','method','env']).size()==180).all()
assert (d.groupby(['env','world','method']).reward.nunique().loc[:,:, 'permanent']==1).all()
a=d[d.method=='selected'].set_index(['job','env','world'])
b=d[d.method=='no_gate'].set_index(['job','env','world'])
assert (b.gate==0).all()
assert (a.reward[a.gate==0]==b.reward[a.gate==0]).all()
assert (d.reward.abs()+0<=1).all()
print('All checks passed')
