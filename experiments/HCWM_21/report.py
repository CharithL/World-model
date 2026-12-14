import pandas as pd,numpy as np,matplotlib.pyplot as plt
from pathlib import Path
s=pd.concat([pd.read_csv(f,names='arm gap split skip resample rehearse'.split()).assign(seed=int(f.stem)) for f in sorted(Path('runs').glob('*.scope'))],ignore_index=True)
assert len(s)==24*12 and (s.skip+s['resample']+s.rehearse==8192).all()
s['score']=np.where(s.split==1,s.rehearse,s['resample'])/8192
s['pref']=(s.rehearse-s['resample'])/8192
s.to_csv('scope.csv',index=False)
np.savez_compressed('scope_genomes.npz',genes=np.stack([np.fromfile(f,np.float32).reshape(2,8,158) for f in sorted(Path('runs').glob('*.scopebin'))]))
print(s.groupby(['arm','gap','split']).mean().round(4))
d=pd.read_csv('branches.csv');e=pd.read_csv('lifetimes.csv');b=pd.read_csv('decoders.csv')
v=d.query('arm==0').groupby(['passive','gap','transplant','seed','cause']).pref.mean().unstack()
w=(v[2]-v[1])/2
assert (w.loc[1]==0).all()
q=e.groupby(['arm','test','seed']).mean()
rng=np.random.default_rng(143);ix=rng.integers(24,size=(20000,24));rows=[]
def ci(n,x):
 x=np.array(x);assert x.shape==(24,)
 rows.append([n,x.mean(),*np.percentile(x[ix].mean(1),[2.5,97.5]),(x>0).sum()])
for delay in (0,1,3,6):ci('paired net '+str(delay),w.loc[0,delay,0])
for p in (1,2,3):ci('swap '+str(p),w.loc[0,1,p])
for t in (2,3,4,5,6,7):ci('life over '+str(t),q.loc[0,0].life-q.loc[0,t].life)
for a in (1,2):ci('life over arm '+str(a),q.loc[0,0].life-q.loc[a,0].life)
for n in ['both','units','traces']:ci('probe '+n,b[(b.arm==0)&(b.features==n)].groupby('seed').accuracy.mean())
for gap in range(3):
 vs=s[s.gap==gap].groupby(['arm','seed']).score.mean()
 ci('context accuracy '+str(gap),vs.loc[0]);ci('context gain '+str(gap),vs.loc[0]-vs.loc[1])
 assert (s[(s.gap==gap)&(s.arm==1)].groupby('seed').pref.std()==0).all()
r=pd.DataFrame(rows,columns='contrast mean lo95 hi95 positive'.split());print(r.round(4).to_string());r.to_csv('intervals.csv',index=False)
fig,(a,c)=plt.subplots(1,2,figsize=(11,4.6))
for ax in (a,c):
 ax.spines[['right','top','left']].set_visible(False);ax.grid(axis='y',color='#e2e5ea');ax.set_axisbelow(True);ax.tick_params(length=0,pad=6)
bar=a.bar(range(4),[q.loc[0,i].life.mean() for i in (4,3,0,5)],color=['#687a8e','#687a8e','#057464','#b36829'])
a.bar_label(bar,fmt='%.1f',padding=4);a.set(xticks=range(4),xticklabels=['No remedy','Plasticity\ndisabled','Evolved','Stay or\nswitch'],ylim=(0,55),ylabel='Mean lifespan (72 encounters maximum)')
a.set_title('Survival on the unfamiliar task',loc='left',weight='bold')
u=r.iloc[:4];c.errorbar([0,1,3,6],u['mean']*100,yerr=np.array([u['mean']-u.lo95,u.hi95-u['mean']])*100,fmt='o-',color='#057464',lw=2,capsize=5)
c.axhline(0,color='#b36829',ls='--');c.set(xticks=[0,1,3,6],xlabel='Identical successes after testing both remedies',ylabel='Correct minus wrong remedy (percentage points)',ylim=(-10,65))
c.set_title('How long did the preference last?',loc='left',weight='bold')
fig.text(.065,.02,'24 population seeds. Error bars show 95% paired bootstrap intervals. Taking no action contributes zero to the net preference.',fontsize=9)
fig.tight_layout(rect=(0,.075,1,1));fig.savefig('HCWM_21.png',dpi=155)
