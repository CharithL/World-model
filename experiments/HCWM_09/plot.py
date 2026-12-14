import pandas as pd, matplotlib.pyplot as plt
a=pd.read_csv('summary.csv')
fig,axes=plt.subplots(1,2,figsize=(11,5))
for ax,scene,title in zip(axes,['normal','lookalikes'],['Distinct appearances','Same visual appearance']):
 for m,c,l in [('full','#00766b','Full agent'),('vision','#9a4c16','Vision only'),('motion','#5265ae','Motion only'),('nearest','#808080','Nearest position')]:
  d=a[(a.scene==scene)&(a['mode']==m)]
  ax.plot(d.gap,d.recall*100,'o-',c=c,label=l,lw=2.5)
 ax.set(ylim=(0,103),xticks=[2,6,12],xlabel='Frames with both senses blocked',title=title)
 ax.grid(axis='y',alpha=.25)
 ax.spines[['top','right']].set_visible(False)
axes[0].set_ylabel('Same track on return (%)')
fig.legend(*axes[0].get_legend_handles_labels(),ncol=4,loc='lower center',frameon=False)
fig.suptitle('Object tracking through sensory gaps',fontsize=17)
fig.tight_layout(rect=(0,.09,1,.99));fig.savefig('tracking.png',dpi=150)
