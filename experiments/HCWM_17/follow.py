from experiment import *
def run(seed):
 r=np.random.default_rng(47000+seed);rho=np.array([.94,.65,.65,.29,.08])
 L=np.linalg.qr(r.normal(size=(D,K)))[0]
 n=N+256;u=r.normal(size=(n,K));explore=r.normal(size=n)
 a=.8*u[:,0]+.6*explore
 u[:,2]=.6*u[:,2]+.8*a
 z=np.column_stack([lfilter([np.sqrt(1-v*v)],[1,-v],u[:,j]) for j,v in enumerate(rho)])[256:]
 x=z@L.T+.065*r.normal(size=(N,D));w=first(r,x)
 h=x[4096:]@w;a=a[4352:];explore=explore[4352:]
 v=r.normal(size=(H,H));v/=np.linalg.norm(v,axis=0)
 multi=pair(h,1)+.6*pair(h,3)+.4*pair(h,8)
 rows=[]
 for mode,cmd in [('all',a),('exploration',explore/.6),('shuffled',r.permutation(explore)/.6)]:
  m=cmd@h/len(h);b=compete(multi+6*np.outer(m,m),v)
  yh=h@b;enc=w@b
  beta=yh.T@cmd/len(h)
  ar=np.clip((yh[1:]*yh[:-1]).sum(0)/(yh[:-1]**2).sum(0),-.99,.99)
  # Local one-step residual update for each recurrent synapse, accumulated over samples.
  src=yh[:-1];dst=yh[1:];R=np.zeros((H,H))
  xx=src.T@src/len(src);xy=src.T@dst/len(src)
  for epoch in range(120):R+=.45*(xy-xx@R)
  for fit in ['diagonal','coupled']:
   for lag in [0,3,7]:
    p=enc@(beta*ar**lag if fit=="diagonal" else beta@np.linalg.matrix_power(R,lag))
    # Exact paired impulse response. Same initial states and exogenous noise.
    truth=L[:,2]*.8*np.sqrt(1-rho[2]**2)*rho[2]**lag
    rows.append([seed,mode,fit,lag,np.linalg.norm(p-truth)/np.linalg.norm(truth),abs(L[:,0]@p),L[:,2]@p])
 return rows
if __name__=='__main__':
 with Pool(5) as pool:rows=pool.map(run,range(48))
 d=pd.DataFrame(sum(rows,[]),columns='seed mode fit lag relative_error spurious actual_axis'.split())
 d.to_csv('exploration.csv',index=False)
 print(d.groupby(['mode','fit','lag']).mean().round(4))
