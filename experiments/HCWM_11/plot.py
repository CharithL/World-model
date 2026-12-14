import pandas as pd,numpy as np,matplotlib.pyplot as plt
x=pd.read_csv('order.csv')
d=x.query("gap==12")
assert len(d)==480
a=d.groupby('mode').apply(lambda z:pd.Series({k:np.average(z[k],weights=z.eligible) for k in ['binding','within1','distance']}))
print(a)
a.to_csv('location.csv')
fig,ax=plt.subplots(1,2,figsize=(11,4.6))
for axis,title,k in zip(ax,['Choose between two locations','Find the target within one grid unit'],['binding','within1']):
 v=100*a.loc[['ordered','repeat','reverse','snapshot'],k]
 p=axis.barh(['Ordered','Repeated last','Reversed','Last image'],v,color=['#06776b','#6483b3','#ae6344','#6e7681'])
 axis.invert_yaxis();axis.set_xlim(0,105 if k=='binding' else 25)
 axis.bar_label(p,fmt='%.1f%%',padding=3)
 axis.set_title(title);axis.spines[['top','right','left']].set_visible(False)
 if k=='binding':axis.axvline(50,ls=':',c='black')
fig.suptitle('After 12 blind frames',fontsize=17)
fig.tight_layout();fig.savefig('comparison.png',dpi=170)
