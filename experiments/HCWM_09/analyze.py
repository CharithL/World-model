import numpy as np,pandas as pd
x=pd.read_csv('final.csv')
assert len(x)==60*5*9*8 and x.energy.min()>0
assert (x.correct+x.wrong<=x.before).all() and x[x['mode']=='reset'].correct.sum()==0
def group(by):
 a=x.groupby(by).sum(numeric_only=True)
 return pd.DataFrame(dict(recall=a.correct/a.before,wrong=a.wrong/a.before,lost=1-(a.correct+a.wrong)/a.before,position=a.error_sum/a.predicted,false_link=a.false_link/a.replacement,eligible=a.before,correct=a.correct,replacements=a.replacement))
a=group(['scene','gap','mode']);a.to_csv('summary.csv')
print(a.loc['normal'].round(3).to_string())
print(a.xs(12,level='gap').recall.unstack().round(3))
print(group(['scene','mode']).loc['replacement'].round(3))
b=group(['scene','gap','seed','mode']).recall.unstack()
idx=np.random.default_rng(875).integers(60,size=(5000,60))
out=[]
for (s,g),df in b.groupby(level=[0,1]):
 for m in df:
    v=(df.full-df[m]).to_numpy()
    out.append([s,g,m,v.mean(),*np.percentile(v[idx].mean(1),[2.5,97.5])])
c=pd.DataFrame(out,columns='scene gap control gain low high'.split());c.to_csv('paired.csv',index=False)
print(c.query('gap==12 and scene in ["normal","lookalikes","turn"]').round(4).to_string(index=False))
print(x.energy.min(),x.query('scene=="normal" and mode=="full"').eval('before').sum()/x.query('scene=="normal" and mode=="full"').objects.sum())
