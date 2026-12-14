from simulate import *
r=np.random.default_rng(7)
x=r.normal(size=(4,9,9,12))
post=np.stack([views(x,d)[i] for i,d in enumerate(D)])
assert np.array_equal(movement(views(x,[0,0]),post,np.arange(4)),D)
a=np.arange(25).reshape(1,5,5)
f,l=plan(a,D)
assert l[0,0]==22 and l[0,1]==12 and f[0,0]==17
assert np.allclose(outcomes(np.zeros((4,5,5),int),D,np.ones(4,int),2).sum(1),1)
with open('runs.csv') as file: rows=list(csv.DictReader(file))
assert len(rows)==640
for i in range(0,len(rows),8):
    assert float(rows[i+6]['endpoint_MAE'])==0
    assert max(float(m['route_reward']) for m in rows[i:i+8])==float(rows[i+6]['route_reward'])
with open('adaptation.csv') as file: assert len(list(csv.DictReader(file)))==1280
print('Checks passed')
