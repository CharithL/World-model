import numpy as np,pandas as pd
from multiprocessing import Pool
def process(seed):
 path=f'runs/{seed:02d}'
 e=pd.read_csv(path+'.eco',names='arm member test life accuracy remedy healthy_use recovery_skip'.split()).assign(seed=seed)
 q=pd.read_csv(path+'.pair',names='arm member rep passive gap cause transplant action'.split())
 q['correct']=q.action==q.cause;q['abstain']=q.action==0
 q['pref']=(q.action==2).astype(int)-(q.action==1).astype(int)
 df=q.groupby(['arm','passive','gap','transplant','cause'])[['correct','pref','abstain']].mean().reset_index().assign(seed=seed)
 a=q[q.passive==1].action.to_numpy().reshape(-1,2);assert np.array_equal(a[:,0],a[:,1])
 h=np.fromfile(path+'.hidden',np.float32).reshape(3,8,512,2,14).astype(float)
 rows=[]
 for arm in range(3):
  for member in range(8):
   for name,feat in [('units',h[arm,member,:,:,:8]),('traces',h[arm,member,:,:,8:]),('both',h[arm,member])]:
    X=feat.reshape(1024,-1);Y=np.tile([-1.,1.],512)
    X=X-X[:512].mean(0)
    w=np.linalg.solve(X[:512].T@X[:512]+.1*np.eye(X.shape[1]),X[:512].T@Y[:512])
    acc=np.mean((X[512:]@w>=0)==(Y[512:]>0))
    rows.append([seed,arm,member,name,acc])
 g=np.fromfile(path+'.bin',np.float32).reshape(3,2,8,158)
 assert np.array_equal(g[0,0],g[2,0])
 return e,df,rows,g
if __name__=='__main__':
 with Pool(5) as pool:e,d,b,g=zip(*pool.map(process,range(24)))
 e=pd.concat(e);d=pd.concat(d);b=pd.DataFrame(sum(b,[]),columns='seed arm member features accuracy'.split())
 np.savez_compressed('genomes.npz',genomes=np.array(g))
 e.to_csv('lifetimes.csv',index=False);d.to_csv('branches.csv',index=False);b.to_csv('decoders.csv',index=False)
 print(e.groupby(['arm','test']).mean().round(3).to_string())
 print(d[d.passive==0].groupby(['arm','gap','transplant'])[['correct','abstain']].mean().round(3))
 print(b.groupby(['arm','features']).accuracy.mean())
