import pandas as pd,matplotlib.pyplot as plt
r=pd.read_csv('results.csv');t=pd.read_csv('probe.csv')
fig,ax=plt.subplots(1,2,figsize=(11,5))
for m,c,name in [('plastic','#06756b','Plastic network'),('fixed','#7742a6','Fixed hidden weights'),('snapshot','#a95319','Last image'),('static','#65748b','No recurrence')]:
 d=r[(r['mode']==m)&(r.metric=='binding')]
 ax[0].plot(d.gap,d['mean']*100,'o-',color=c,label=name,lw=2)
 if m in ['plastic','fixed']:
  a=t[t['mode']==m].groupby('gap').old_binding.mean()
  ax[1].plot(a.index,a*100,'o-',color=c,lw=2)
for a,title in zip(ax,['Predicting the new locations','Decoding the last visible locations']):
 a.set(xticks=[0,2,6,12],ylim=(45,103),title=title,xlabel='Blind frames')
 a.spines[['right','top']].set_visible(False)
 a.axhline(50,ls=':',color='#aaa');a.grid(axis='y',alpha=.2)
ax[0].set_ylabel('Correct appearance–location pairing (%)')
fig.legend(*ax[0].get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False)
fig.suptitle('What survives a gap in perception?',fontsize=16)
fig.tight_layout(rect=(0,.09,1,.98));fig.savefig('memory.png',dpi=160)
