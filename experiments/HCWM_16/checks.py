from study import *
def task(s):
 data=[]
 for k in [3,4,6,12]:
  r=np.random.default_rng(55000+100*k+s)
  l=loadings(r,k);x,z=draw(r,l,N*4)
  w0=r.normal(size=(D,H))*.01
  for case in (['standard','weak','rotated','highnoise'] if k==3 else ['standard']):
   a=x
   if case=='weak':a=x-.9*z[:,2:3]*l[:,2]/10
   if case=='highnoise':a=x+r.normal(size=x.shape)*.15
   if case=='rotated':
    q=np.linalg.qr(r.normal(size=(3,3)))[0]
    a=((z@q)@(l@q).T)/10+(x-z@l.T/10)
    assert np.allclose(x,a)
   w=w0
   start=0
   for end in [512,4096,16384]:
    w=learn(a[start:end],w)
    start=end
    ss=np.linalg.svd(w,compute_uv=False)
    data.append([s,k,case,end,*[(ss>c).sum() for c in [.25,.5,.75]],(ss@ss)**2/sum(ss**4)])
 return data
if __name__=='__main__':
 with Pool(5) as p:rows=p.map(task,range(32))
 d=pd.DataFrame(sum(rows,[]),columns='seed k condition n low count high pr'.split())
 d.to_csv('checks.csv',index=False)
 print(d.groupby(['k','condition','n'])[['low','count','high','pr']].mean().round(3).to_string())
