import pandas as pd,numpy as np
for prefix in ['','zero/']:
 t=pd.read_csv(prefix+'test.csv')
 v=t.iloc[:,16:].values
 h=v[:,:-1].reshape(-1,5,5)
 def delta(x,y,w):
  return .15*(v[:,-1]+(h[:,:,4]*np.maximum(0,h[:,:,0]*x+h[:,:,1]*y+h[:,:,2]*w+h[:,:,3])).sum(1))
 for i,w in enumerate([-.8,-.4,0,.4,.8]):
  m=(delta(1,1,w)+delta(-1,-1,w)-delta(1,-1,w)-delta(-1,1,w))/4
  assert np.allclose(m,t.iloc[:,11+i])
 if prefix:
  assert abs(pd.read_csv(prefix+'history.csv').query('generation==0').interaction).max()<1e-12
 print(prefix,t.query('neutral==0 and goal==1').full.mean())
