from recurrent import *
import pandas as pd
for name,n in [('motion',1800),('composition',500),('conflict',100),('bg',100),('transfer',1800),('recurrent',1000)]:
    df=pd.read_csv(name+'.csv')
    assert len(df)==n and df.seed.nunique()==100 and np.isfinite(df.select_dtypes('number')).all().all()
for s in range(100):
    a=np.random.default_rng(14000+s);b=np.random.default_rng(14000+s)
    for n,c in [(N,True),(N,False),(M,False)]:
        one=streams(a,n,c);two=sample(b,n,c)
        for j in [0,1,2,4,5]:assert np.array_equal(one[j],two[j])
        shift=np.arange(-4,5)
        assert np.array_equal(one[3],shift[np.stack([(np.roll(two[3],v,1)*two[4]).sum(1) for v in shift]).argmax(0)])
print(df.groupby(['mode','plastic']).mean())
z=df.query("mode=='B'").pivot(index='seed',columns='plastic',values='accuracy')
d=(z[True]-z[False]).values
print(d.mean(),np.percentile(np.random.default_rng(123).choice(d,(10000,100)).mean(1),[.5,99.5]))
