from core import *
import pandas as pd
from scipy.stats import t
def gather(stage):
    out=[]
    for seed in range(31101,31125):
        z=json.loads(Path(f'results/{stage}_{seed}.json').read_text())
        for k,v in z.items():
            out.append(dict(seed=seed,task=int(k),**v))
    d=pd.DataFrame(out)
    assert not d.isna().any().any()
    return d
def summarize(stage):
    d=gather(stage)
    if stage=='early':
        for x in ['answer','check']:d[x+'_adv']=d['full_'+x]-d['pref_'+x]
        d['product_gain']=d.joint_edit_AC-d.single_edit_AC
    if stage=='utility':
        d['decode_adv']=d.full_nonlinear-d.pref_nonlinear
    d.to_csv(f'results/{stage}_seeds.csv',index=False)
    a=d.drop(columns='seed').groupby('task')
    m=a.mean();b=a.sem()*t.ppf(.975,23)
    g=pd.concat({'mean':m.T,'lo':(m-b).T,'hi':(m+b).T},axis=1)
    g.to_csv(f'results/{stage}_summary.csv')
    print(g.round(4).to_string())
if __name__=='__main__':
    for name in sys.argv[1:]:summarize(name)
