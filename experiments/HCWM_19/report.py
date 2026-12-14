import numpy as np,pandas as pd,matplotlib.pyplot as plt
from analyze import arms
from pathlib import Path
b=pd.read_csv('decoders.csv');p=pd.read_csv('histories.csv');e=pd.read_csv('survival.csv')
assert len(b)==24*3*8 and len(e)==24*3*9
q=[]
for s in range(24):
 x=np.fromfile(f'runs/{s:02d}.outputs',np.float32).reshape(3,256,8,4,2,2,2,2,2)
 for i,arm in enumerate(arms):
  g=np.abs(x[i,...,0]);l=x[i,...,1]
  for j in range(2):
   for k in range(2):
    v=(l[:,:,j]>g[:,:,k]).mean((0,1,3,4,5))
    q.append([s,arm,j,k,*v])
c=pd.DataFrame(q,columns='seed arm inspect_history food_history conflict agree'.split());c.to_csv('crossed.csv',index=False)
print(c.groupby(['arm','inspect_history','food_history']).agree.mean())
m=p.groupby(['arm','history','agree','seed']).inspect.mean()
for a in arms:
 for j in range(2):
  v=c[(c.arm==a)&(c.inspect_history==j)&(c.food_history==j)]
  assert np.allclose(v.agree,m[a,['reliable','weak'][j],1].values)
r=np.random.default_rng(72);ix=r.integers(24,size=(20000,24));rows=[]
def ci(name,x):
 x=np.asarray(x);assert x.shape==(24,) and np.isfinite(x).all()
 rows.append([name,x.mean(),*np.percentile(x[ix].mean(1),[2.5,97.5]),(x>0).sum()])
def life(a,t):return e[(e.arm==a)&(e.test==t)].sort_values('seed').life.values
for a in arms:
 v=m[a,'weak'].groupby(level=1).mean()-m[a,'reliable'].groupby(level=1).mean()
 ci(a+' history',v)
 for j in range(2):ci(a+' history agree='+str(j),m[a,'weak',j]-m[a,'reliable',j])
 z=b[b.arm==a].groupby('seed').mean(numeric_only=True)
 for name in ['activity','weights','internal','full','margin','shortcut','choice','last_error']:
  ci(a+' Brier improvement '+name,z.input-z[name])
 ci(a+' internal advantage vs shortcut',z.shortcut-z.internal)
 ci(a+' full advantage vs shortcut',z.shortcut-z.full)
 ci(a+' risk difference within cue cells',z['cov']/z['var'])
 print(a,z.mean().round(5).to_dict())
ci('weight transplant on agreement',m['plastic','weak_weights',1]-m['plastic','reliable',1])
def crossed(j,k):return c[(c.arm=='plastic')&(c.inspect_history==j)&(c.food_history==k)].agree.to_numpy()
ci('look only',crossed(1,0)-crossed(0,0));ci('food only',crossed(0,1)-crossed(0,0))
a=p[(p.arm=='plastic')&p.history.isin(['weak','reliable'])]
for k in ['expensive','high_energy']:
 z=a.groupby(['seed',k]).inspect.mean().unstack()
 print(k,z.mean());ci('high minus low '+k,z[1]-z[0])
for t in ['no_update','blocked','always','reset','conflict_only']:ci('life vs '+t,life('plastic','normal')-life('plastic',t))
for t in ['normal','inverted','new_levels']:ci('vs fixed '+t,life('plastic',t)-life('fixed',t))
res=pd.DataFrame(rows,columns='metric mean low high positive'.split());res.to_csv('intervals.csv',index=False);print(res.round(5).to_string(index=False))
fig,axs=plt.subplots(1,2,figsize=(11,4.5))
for ax in axs:
 ax.spines[['top','right','left']].set_visible(False);ax.set_axisbelow(True);ax.grid(axis='y',color='#e0e6ed')
colors=['#14746e','#cb702a']
for j,h in enumerate(['reliable','weak']):
 vals=[100*m[a,h,1].mean() for a in arms]
 bar=axs[0].bar(np.arange(3)+(j-.5)*.38,vals,.36,color=colors[j],label=['Reliable history','Unreliable history'][j]);axs[0].bar_label(bar,fmt='%.1f%%',padding=3)
axs[0].set(xticks=range(3),xticklabels=['Plastic','Fixed','Unpredictable\nreliability'],ylim=(0,64),ylabel='Inspection rate (%)')
axs[0].legend(frameon=False,ncol=2,fontsize=9,loc='upper center')
axs[0].set_title('Matched cues that agree',loc='left',weight='bold')
z=b[b.arm=='plastic'].mean(numeric_only=True)
vals=[100*(1-z[k]/z.input) for k in ['activity','internal','shortcut','margin','full']]
bar=axs[1].barh(range(5),vals,color=['#14746e','#14746e','#cb702a','#435e82','#435e82']);axs[1].bar_label(bar,fmt='%.1f%%',padding=3)
axs[1].set(yticks=range(5),yticklabels=['Recurrent activity','Activity + traces','Recent cue errors','Decision outputs','All internal signals'],xlim=(0,10),xlabel='Reduction in Brier score (%)')
axs[1].set_title('Predicting mistakes before feedback',loc='left',weight='bold')
fig.text(.06,.02,'24 populations per condition. The prediction baseline uses the current sensory pair alone, with price and energy held fixed.',fontsize=9)
fig.tight_layout(rect=(0,.08,1,1));fig.savefig('HCWM_19.png',dpi=155)
