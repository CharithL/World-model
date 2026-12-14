import experiment as e, interaction as h
import numpy as np
w=np.zeros((8,8));w[2,1]=w[1,0]=.8
d=e.tests(8)
t=np.linalg.inv(np.eye(8)-w)
assert np.isclose(t[2,0],.64)
assert np.allclose(e.exact(w,np.arange(8),d,True),e.rollout(w,d))
# Exact randomized intervention moments supplied as a synthetic matrix.
assert np.allclose(e.fit(t.T,np.eye(8),'residual'),w,atol=.001)
w[2,:2]=.4
b=np.zeros((8,36)); b[1,0]=.8;b[2,8]=.8
assert np.allclose(h.predict(b,d),e.exact(w,np.arange(8),d,True))
a=e.exact(w,np.arange(8),d,True)
assert np.isclose(a[0,2],.8) and np.isclose(a[1,2],-.8)
print('Checks passed')
