import numpy as np,pandas as pd,matplotlib.pyplot as plt
from pathlib import Path
l=pd.read_csv('delay.csv')
now=pd.concat([pd.read_csv(f,names=l.columns) for f in sorted(Path('runs').glob('now*.txt'))],ignore_index=True)
assert len(now)==192
now.to_csv('immediate.csv',index=False)
print(now.mean())
np.save('immediate.npy',np.stack([np.fromfile(f,np.float32).reshape(8,108) for f in sorted(Path('runs').glob('now*.bin'))]))
m=pd.read_csv('means.csv').query('test=="normal"')
d=pd.read_csv('results.csv').query('test=="normal" and env=="reversal"')
colors=['#0a796e','#c17122','#53647e'];labels=['Outcome-modulated','Unmodulated','Fixed synapses']
fig,axes=plt.subplots(1,2,figsize=(12,4.7))
for ax in axes:
 ax.spines[['right','top','left']].set_visible(False);ax.grid(axis='y',color='#e1e6e9');ax.set_axisbelow(True)
for i,a in enumerate(['mod','plain','fixed']):
 y=m[m.arm==a].set_index('env').loc[['stable','one','six','reversal']].life
 axes[0].bar(np.arange(4)+.24*(i-1),y,.22,color=colors[i],label=labels[i])
 z=d[d.arm==a][['t%d'%t for t in range(64)]].values*100
 axes[1].plot(np.arange(1,65),z.mean(0),color=colors[i],lw=2)
axes[0].set(xticks=range(4),xticklabels=['Stable','One random\npair','Six random\npairs','Six pairs +\nreversal'],ylim=(0,66),ylabel='Mean lifespan (64 steps maximum)')
axes[1].axvline(32.5,color='#495568',ls='--');axes[1].set(xlim=(1,64),ylim=(0,105),xlabel='Encounter',ylabel='Correct choices (%)')
axes[1].text(34,10,'Rules reverse',fontsize=9)
axes[0].set_title('Survival across environments',loc='left',weight='bold',pad=14)
axes[1].set_title('Relearning after feedback changes',loc='left',weight='bold',pad=14)
fig.legend(loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.5,.045))
fig.text(.5,.02,'24 populations per condition. Choice curves include all replay trials, even after energy reaches zero.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.13,1,1),w_pad=3);fig.savefig('HCWM_14.png',dpi=165)
