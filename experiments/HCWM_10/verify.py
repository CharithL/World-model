from sim import *
import pandas as pd
r=np.random.default_rng(31)
a=Arena(r,64)
f=a.frame()
import copy
other=copy.deepcopy(a)
other.p=(other.p+2)%L;other.tint*=-1
x,_=sense(a,f,np.random.default_rng(1),np.ones(64,bool))
y,_=sense(other,other.frame(),np.random.default_rng(1),np.ones(64,bool))
assert np.array_equal(x,y) and not x[:,:129].any()
a.tint[:,[0,1]]=a.tint[:,[1,0]]
g=a.frame()
assert np.allclose(g[:,64:]-f[:,64:],2*a.tint[:,0,None]*(a.light[:,0]-a.light[:,1]),atol=1e-6)
t=pd.read_csv('probe.csv')
assert len(t)==960
print(t.groupby(['mode','gap']).old_binding.mean())
print('Masked sensor, swapped image and row checks passed')
