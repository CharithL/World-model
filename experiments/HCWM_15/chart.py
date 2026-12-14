import pandas as pd,numpy as np,matplotlib.pyplot as plt
b=pd.read_csv('shortcut.csv').heuristic.values
d=pd.read_csv('lateral.csv').query('env==3 and regime==1 and mode==0').groupby('seed').score.mean().values
ix=np.random.default_rng(74).integers(24,size=(20000,24))
print(b.mean(),(d-b).mean(),np.percentile((d-b)[ix].mean(1),[2.5,97.5]))
m=pd.read_csv('means.csv')
f=m.query("world=='two' and net=='pooled' and test=='normal'").set_index('probe')
p=pd.read_csv('lateral.csv').query('env==3 and regime==1').groupby('mode').score.mean()
fig,ax=plt.subplots(1,2,figsize=(11.5,4.3))
for a,title,vals,names in [(ax[0],'Did the second choice change?',f.loc[['linked','unrelated','distracted'],'change'].values,['Linked food','Unrelated food','Linked after two\ndistractors']),(ax[1],'Was the second choice correct?', [p[0],b.mean(),p[3]],['Plastic links','Last-outcome\nrule','Links erased'])]:
 a.set_title(title,loc='left',fontsize=14,weight='bold',pad=14)
 bars=a.bar(range(3),np.array(vals)*100,color=['#047867','#667996','#c07733'],width=.66)
 a.set_xticks(range(3),names);a.set_ylim(0,105);a.set_yticks([0,25,50,75,100],['0%','25%','50%','75%','100%']);a.spines[:].set_visible(False);a.set_axisbelow(True);a.grid(axis='y',color='#dde5ed');a.tick_params(length=0,pad=6)
 a.bar_label(bars,fmt='%.1f%%',padding=3)
ax[1].axhline(50,color='#52616a',linestyle='--',lw=1)
fig.text(.06,.035,'Two inherited groups. Only feedback on the first food differs.',fontsize=9)
fig.text(.55,.035,'Relationships randomized at birth. Chance is 50%.',fontsize=9)
fig.tight_layout(rect=(0,.09,1,1),w_pad=3);fig.savefig('HCWM_15.png',dpi=150)
