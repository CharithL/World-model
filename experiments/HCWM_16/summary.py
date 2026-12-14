from pathlib import Path
import pandas as pd,numpy as np,matplotlib.pyplot as plt
d=pd.read_csv('dim.csv');t=pd.read_csv('transfer.csv')
e=pd.concat([pd.read_csv(f,names='seed k cost test member width rate decay gate carry inhibition life accuracy expense'.split()) for f in sorted(Path('finalruns').glob('*.csv'))],ignore_index=True)
assert len(e)==24*6*12 and len(d)==224*3 and np.isfinite(e).all().all()
assert (t.query('model=="direct"').accuracy==.5).all()
e.to_csv('ecology.csv',index=False)
m=e.groupby(['k','cost','test']).mean()
print(m[['width','life','accuracy']].round(4))
m.to_csv('evo_means.csv')
w=t.query('k==3').pivot(index='seed',columns='model',values='accuracy')
rng=np.random.default_rng(47)
out=[]
def ci(n,x):
 x=np.asarray(x)
 out.append([n,x.mean(),*np.percentile(rng.choice(x,(20000,len(x))).mean(1),[2.5,97.5])])
for c in w:ci(c,w[c])
for c in ['two_hop','broken']:ci('partial minus '+c,w.partial-w[c])
for k in [1,3,8]:
 v=e.query('test==0 and k==@k').groupby(['seed','cost']).width.mean().unstack()
 ci('width cost minus free '+str(k),v[1]-v[0])
a=pd.DataFrame(out,columns='contrast mean low high'.split());print(a.round(5));a.to_csv('intervals.csv',index=False)
print(d.query('k==3 and model=="full"').groupby('count').size())
fig,axs=plt.subplots(1,2,figsize=(11,4.7))
for ax in axs:
 ax.spines[['top','right','left']].set_visible(False);ax.set_axisbelow(True);ax.grid(axis='y',color='#e2e8ef')
ax=axs[0];ks=[0,1,2,3,5,8,12]
ax.plot(ks,ks,ls='--',lw=1.5,color='#96a0ac',label='Exact recovery')
for name,label,col in [('full','All sensors','#007c76'),('partial','A+B or B+C','#bd641a')]:
 df=d[d.model==name].groupby('k')['count']
 ax.errorbar(ks,df.mean(),yerr=df.std(),marker='o',label=label,color=col,capsize=3)
ax.set(xticks=ks,xlabel='Hidden processes in simulator',ylabel='Strong dimensions in learned weights',ylim=(-.5,13))
ax.legend(frameon=False);ax.set_title('How many dimensions emerged?',loc='left',weight='bold')
ax=axs[1];names=['broken','two_hop','partial','oracle']
ax.barh(range(4),w[names].mean()*100,color=['#a3b0bc','#bd641a','#007c76','#53647e'])
ax.set(yticks=range(4),yticklabels=['Shuffled B','Two-hop rule','Local network','Known mixing'],xlim=(0,100),xlabel='Correct signs for hidden C sensors (%)')
for i,n in enumerate(names):ax.text(w[n].mean()*100+1,i,f'{w[n].mean()*100:.1f}%',va='center')
ax.axvline(50,ls='--',color='#405565',lw=1)
ax.set_title('Can A predict C with three processes?',loc='left',weight='bold')
fig.text(.05,.025,'32 independent worlds per condition, 4,096 learning observations each. Error bars show one standard deviation.',fontsize=9)
fig.tight_layout(rect=(0,.07,1,1));fig.savefig('HCWM_16.png',dpi=160)
