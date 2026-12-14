import numpy as np, pandas as pd, matplotlib.pyplot as plt
from experiment import *
x=pd.read_csv('units.csv');e=pd.read_csv('exploration.csv')
assert len(e)==48*3*2*3 and np.isfinite(e.relative_error).all()
r=np.random.default_rng(81)
L=np.linalg.qr(r.normal(size=(100,5)))[0]
R=np.eye(5);R[1:3,1:3]=[[.6,-.8],[.8,.6]]
rho=np.array([.94,.65,.65,.29,.08])
assert np.allclose(R@np.diag(rho),np.diag(rho)@R)
z=r.normal(size=(1024,5))
assert np.allclose(z@L.T,(z@R)@(L@R).T)
assert not np.allclose(L[:,2],(L@R)[:,2])
# Test exact intervention equation by replaying matched random innovations.
for t in range(48):
 state=r.normal(size=5);s=state.copy()
 for lag in range(8):
  noise=r.normal(size=5)
  state=state*rho+noise;s=s*rho+noise
  if lag==0:s[2]+=.8*np.sqrt(1-rho[2]**2)
  assert np.allclose(L@(s-state),L[:,2]*.8*np.sqrt(1-rho[2]**2)*rho[2]**lag)
ix=r.integers(48,size=(20000,48))
out=[]
for lag in [0,3,7]:
 d=e[e.lag==lag].pivot(index='seed',columns=['mode','fit'],values='relative_error')
 for m in [('all','diagonal'),('exploration','diagonal'),('exploration','coupled')]:
  v=d[m].values
  out.append([lag,*m,v.mean(),*np.percentile(v[ix].mean(1),[2.5,97.5])])
p=pd.DataFrame(out,columns='lag cue dynamics error low high'.split());p.to_csv('follow_intervals.csv',index=False)
print(p.round(4))
fig,(a,b)=plt.subplots(1,2,figsize=(12,4.5))
q=x[(x.world=='tied')&x.source.isin([1,2])].groupby('model').isolation.mean()
vals=q[['sensory','multi','shuffled','combined']].values*100
colors=['#64758a','#cf7626','#64758a','#02756e']
a.barh(range(4),vals,color=colors)
for i,v in enumerate(vals):a.text(v-1.5,i,f'{v:.1f}%',ha='right',va='center',color='white',weight='bold')
a.set(yticks=range(4),yticklabels=['Sensory only','Timing','Timing + shuffled action','Timing + true action'],xlim=(0,102),xlabel='Response in the matched unit (%)')
a.set_title('Separating two equally persistent signals',loc='left',weight='bold')
for j,label in enumerate(['Whole action, separate units','Random component, separate units','Random component, coupled units']):
 v=p.iloc[j::3]
 b.plot(v.lag,v.error*100,'o-',color=colors[[0,1,3][j]],label=label,lw=2)
b.set(xticks=[0,3,7],xlabel='Steps after action',ylabel='Relative error (%)',ylim=(0,428))
b.set_title('Estimating effects with a confounder',loc='left',weight='bold')
b.legend(frameon=False,fontsize=9)
for ax in (a,b):ax.spines[['right','top']].set_visible(False)
fig.tight_layout(w_pad=3);fig.savefig('HCWM_17.png',dpi=160)
