import sim, original,numpy as np
rng=np.random.default_rng(45)
a=original.Net(np.random.default_rng(1),'plastic')
b=sim.Net(np.random.default_rng(1),'base')
for _ in range(24):
 x=rng.normal(size=(8,133)).astype('f')
 err=rng.normal(size=(8,128)).astype('f')
 assert np.allclose(a.step(x,True),b.step(x,True),atol=2e-6)
 a.update(err);b.update(err)
assert np.allclose(a.w,b.w,atol=1e-6)
a=sim.Net(rng,'bp')
for n in ['w','rec','rate','out']:setattr(a,n,getattr(a,n).astype(float))
a.out[:]=rng.normal(0,.03,a.out.shape)
X=rng.normal(size=(6,4,133));Y=rng.normal(size=(6,4,128))
def loss():
 a.reset();s=0
 for x,y in zip(X,Y):
    e=a.step(x,True)-y;a.update(-e);s+=.5*np.sum(e*e)
 return s
loss()
for w,g in zip((a.w,a.rec,a.out),a.backward()):
 for i in range(10):
    d=rng.normal(size=w.shape);d/=np.linalg.norm(d)
    w+=1e-5*d;p=loss();w-=2e-5*d;q=loss();w+=1e-5*d
    assert abs((p-q)/2e-5-(d*g).sum())<1e-5
print('HCWM 1.0 equivalence and 30 BPTT gradient checks passed')
