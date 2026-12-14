import pandas as pd,numpy as np,matplotlib.pyplot as plt
from pathlib import Path
s=pd.concat([pd.read_csv(f,names='seed test life low high correct'.split()) for f in sorted(Path('runs').glob('*.shift'))])
d=pd.read_csv('follow.csv')
a=d[(d.world=='adaptive')&(d.test=='normal')]
assert np.allclose(s[s.test==0].life,a.life) and len(s)==96
assert np.allclose(s[s.test==6].low,a.weak)
assert np.allclose(d[(d.world=='fixed')&(d.test=='normal')].life,d[(d.world=='fixed')&(d.test=='disabled')].life)
print(s.groupby('test').mean());s.to_csv('shift.csv',index=False)
print((a.use4>.90).sum(),a.use1.mean(),a.use4.mean())
m=pd.read_csv('follow_means.csv').set_index(['world','test'])
fig,axes=plt.subplots(1,2,figsize=(11.2,4.7))
colors=['#007865','#526584','#c5682a']
for ax in axes:
 ax.spines[['top','right','left']].set_visible(False);ax.set_axisbelow(True);ax.grid(axis='y',color='#dce3e8');ax.set(ylim=(0,104),yticks=np.arange(0,101,20));ax.tick_params(length=0,pad=5)
p=axes[0]
z=np.arange(3)
for i,key in enumerate(['weak','strong']):
 v=np.array([m.loc[(w,'normal'),key] for w in ['adaptive','fixed','sham']])*100
 bars=p.bar(z+(i-.5)*.38,v,.36,color=colors[i],label=['Weak cue','Strong cue'][i]);p.bar_label(bars,fmt='%.1f%%',padding=3,fontsize=9)
p.set(xticks=z,xticklabels=['Plastic','Fixed','Uninformative\ntouch'],ylabel='First action was a touch (%)')
p.set_title('When did they seek information?',loc='left',weight='bold')
p.legend(frameon=False,loc='upper right',fontsize=9)
p=axes[1]
for i,(w,te,label) in enumerate([('adaptive','normal','Plastic'),('fixed','normal','Fixed'),('adaptive','switched','Plastic, switch halfway')]):
 v=m.loc[(w,te),['use1','use2','use3','use4']].values*100
 p.plot(range(4),v,'o-',lw=2.5,color=colors[i],label=label)
p.axvline(1.5,color='#848f9a',ls=':');p.set(xticks=range(4),xticklabels=['1–12','13–24','25–36','37–48'],xlabel='Encounters',ylabel='Useful surface among first touches (%)')
p.set_title('Could they learn where to look?',loc='left',weight='bold')
p.legend(frameon=False,loc='lower left',fontsize=9)
fig.text(.06,.02,'Means across 24 populations. Diagnostic replay continues after energy depletion. Surface choice is conditional on touching first.',fontsize=9)
fig.tight_layout(rect=(0,.085,1,1),w_pad=3);fig.savefig('HCWM_18.png',dpi=160)
