"""Validate the original files, all new parameter arrays and all aggregate metrics."""
from pathlib import Path
import hashlib, numpy as np,pandas as pd
from scipy.stats import t
from summarize import gather
for root,name in [(Path('original'),'SHA256SUMS'),(Path('.'),'archives.sha256')]+[(Path('.'),f.name) for f in Path('.').glob('commitment*.sha256')]:
    for line in (root/name).read_text().splitlines():
        h,f=line.split(None,1)
        assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h,f
assert Path('results/baseline.txt').read_text().splitlines()==[f'{i} verified' for i in range(31101,31125)]
for i in range(31101,31125):
    paths=list(Path('weights').glob(f'{i}_*.npz'))
    assert len(paths)==20
    for p in paths:
        with np.load(p,allow_pickle=False) as z:
            assert all(np.isfinite(z[k]).all() for k in z.files),p
            if 'directions' in p.name.lower():assert z['D'].shape==(32,2)
for stage in ['early','utility','agency','collision','audit','invert','matched']:
    d=pd.read_csv('results/'+stage+'_seeds.csv')
    original=gather(stage)
    assert len(d)==48 and not d.duplicated(['seed','task']).any()
    np.testing.assert_allclose(d[original.columns],original,atol=1e-10)
    grouped=d.drop(columns='seed').groupby('task')
    m=grouped.mean();b=grouped.sem()*t.ppf(.975,23)
    summary=pd.read_csv('results/'+stage+'_summary.csv',header=[0,1],index_col=0)
    expected=pd.concat({'mean':m.T,'lo':(m-b).T,'hi':(m+b).T},axis=1)
    assert summary.index.equals(expected.index)
    np.testing.assert_allclose(summary,expected,atol=1e-10)
    if stage=='agency':assert (d.full_nofeedback==.5).all()
    if stage=='utility':assert (d.replay_difference==0).all()
    if stage=='invert':assert (d.filter(like='_null')==.5).all().all()
    print(stage, 'verified')
print('All 480 parameter files checked. Each study uses the same 24 base seeds.')
m=gather('matched')
assert m.max_residual.max()<1e-5 and m[['A_n','C_n']].min().min()>=30
assert (m[['pref_A','pref_C']]==.5).all().all()
assert (m.reference_agreement==1).all()
print('Matched-score controls verified.')
