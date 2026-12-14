import numpy as np, csv,sys
from multiprocessing import Pool
L=8;K=5;H=128;B=96;S=512
gaps=[0,2,6,12]
grid=np.arange(L,dtype='f')
def wrap(x):return (x+4)%8-4
class Arena:
 def __init__(self,r,n):
    self.r=r;self.n=n
    self.p=r.uniform(0,L,(n,K,2)).astype('f')
    a=r.uniform(0,6.28,(n,K,1))
    self.v=(np.concatenate([np.sin(a),np.cos(a)],2)*r.uniform(.11,.25,(n,K,1))).astype('f')
    self.alive=np.arange(K)<r.integers(2,K+1,(n,1))
    self.tint=r.uniform(-1,1,(n,K)).astype('f')
    self.tint[:,0]=r.choice([-1.,1.],n)*r.uniform(.55,1,n)
    self.tint[:,1]=-self.tint[:,0]
    self.energy=np.full(n,4.)
    self.motor=np.zeros((n,2),'f')
 def frame(self):
    d=wrap(self.p[:,:,:,None]-grid)
    q=np.exp(-d*d/.49)
    self.light=(q[:,:,0,:,None]*q[:,:,1,None,:]).reshape(self.n,K,-1)*self.alive[:,:,None]
    self.odor=(np.exp(-(wrap(self.p-4)**2).sum(2)/6)*self.tint*self.alive).sum(1)
    return np.concatenate([self.light.sum(1),(self.light*self.tint[:,:,None]).sum(1)],1)
 def advance(self,cmd,bounce):
    self.motor=.6*self.motor+.4*cmd
    self.energy-=.018+.15*(self.motor**2).sum(1)
    self.p=(self.p+self.v-self.motor[:,None])%L
    hit=np.zeros(self.n,bool)
    if bounce:
     for i in range(K-1):
      for j in range(i+1,K):
        d=wrap(self.p[:,i]-self.p[:,j])
        h=self.alive[:,j]&((d*d).sum(1)<.85**2)&((d*(self.v[:,i]-self.v[:,j])).sum(1)<0)
        hit|=h
        self.v[h,i],self.v[h,j]=self.v[h,j],self.v[h,i]
    return hit
def sense(a,frame,r,mask):
    cmd=r.uniform(-.16,.16,(a.n,2)).astype('f')
    obs=frame+r.standard_normal(frame.shape,dtype='f')*.025
    odor=a.odor+r.standard_normal(a.n,dtype='f')*.04
    odor[mask]=0
    near=odor>.32
    a.energy+=.10*near-.06*(odor<-.32)
    # Motor reflex towards brighter neighboring activity with exploratory jitter.
    eye=obs[:,:64].reshape(-1,8,8)
    cmd+=.09*np.tanh(np.stack([eye[:,5,4]-eye[:,3,4],eye[:,4,5]-eye[:,4,3]],1))*(~mask[:,None])
    obs[mask]=0;odor[mask]=0
    return np.column_stack([obs,odor*.25,cmd,a.motor+r.standard_normal(cmd.shape,dtype='f')*.01]).astype('f'),cmd
class Net:
 def __init__(self,r,mode):
    self.mode=mode;self.w=r.standard_normal((133,H),dtype='f')*.1
    self.rec=r.standard_normal((H,H),dtype='f')*.045
    self.rate=np.linspace(.12,.92,H,dtype='f')
    self.out=np.zeros((H,128),'f')
    self.h=0
 def step(self,x,learn=False):
    old=self.h if self.mode!='static' else 0
    y=x@self.w
    if isinstance(old,np.ndarray):y+=old@self.rec
    y=np.tanh(1.8*(y-.55*y.mean(1,keepdims=True)))
    if self.mode=='static':self.h=y
    else:self.h=old+(y-old)*self.rate
    if learn and self.mode=='plastic':
        # Oja-like local updates with postsynaptic decay.
        self.w+=.012*(x.T@y/self.h.shape[0]-self.w*(y*y).mean(0))
        self.w/=np.maximum(1,np.linalg.norm(self.w,axis=0))
    return self.h@self.out
 def update(self,error):
    if self.mode!='untrained':self.out+=.9*self.h.T@error/(len(error)*2+np.sum(self.h**2))
def train(seed,bounce,modes):
    nets=[Net(np.random.default_rng(seed+901),m) for m in modes]
    r=np.random.default_rng(seed+600)
    for block in range(4):
        a=Arena(r,B);frame=a.frame()
        for agent in nets:agent.h=0
        durations=r.choice(gaps,(3,B))
        for t in range(72):
            mask=t%24>=24-durations[t//24]
            x,cmd=sense(a,frame,r,mask)
            alive=a.energy>0
            a.advance(cmd*alive[:,None],bounce);frame=a.frame()
            for agent in nets:
                pred=agent.step(x,True)
                # No hidden targets during blind periods; update on reopening only.
                visible=(t%24==23) | (~mask & ((t%24+1)<24-durations[t//24]))
                agent.update((frame-pred)*(visible&alive)[:,None])
    return nets
def run(seed):
    nets=train(seed,True,['plastic','fixed','static'])+train(seed,False,['plastic'])
    for net in nets:net.h=0;assert np.isfinite(net.out).all()
    modes=['plastic','fixed','static','pass_train']
    r=np.random.default_rng(50000+seed)
    a=Arena(r,S); frame=a.frame();mask=np.zeros(S,bool)
    import copy
    for t in range(16):
        x,cmd=sense(a,frame,r,mask)
        preds=[net.step(x) for net in nets]
        if t==15:
            ghost=copy.deepcopy(a);snapshot=x[:,:128]
            shift=np.zeros_like(cmd)
        else:
            a.advance(cmd,True);frame=a.frame()
    start=a.p.copy()
    hits=np.zeros(S,bool);out=[]
    for gap in range(13):
        if gap:
            x,cmd=sense(a,frame,r,~mask)
            preds=[net.step(x) for net in nets]
        hits|=a.advance(cmd,True);ghost.advance(cmd,False)
        frame=a.frame()
        if gap not in gaps:continue
        alt=ghost.frame()
        difference=2*a.tint[:,0,None]*(a.light[:,0]-a.light[:,1])
        # Exclude nearly overlapping targets using simulator only.
        eligible=(wrap(a.p[:,0]-a.p[:,1])**2).sum(1)>1
        moved=eligible&(np.linalg.norm(wrap(a.p[:,:2]-start[:,:2]),axis=2).min(1)>1.5)
        contact=hits&(((frame-alt)**2).sum(1)>.05)
        def prefer(pred,first,other):
            d=((pred-other)**2-(pred-first)**2).sum(1)
            return .5+.5*np.sign(np.where(abs(d)<1e-6,0,d))
        foil=frame.copy();foil[:,64:]-=difference
        for name,p in zip(modes+['snapshot'],preds+[snapshot]):
            bind=prefer(p,frame,foil)
            # signed alignment with correct pair; cancels distractors in target
            alignment=(p[:,64:]*difference).sum(1)
            score=.5+.5*np.sign(alignment)
            collision=prefer(p,frame,alt)
            out.append([seed,gap,name,eligible.sum(),score[eligible].mean(),bind[eligible].mean(),
              ((p-frame)**2).mean(),contact.sum(),collision[contact].mean() if contact.any() else .5,
              ((p-alt)**2).mean(),np.mean(a.energy),moved.sum(),score[moved].sum()])
    return out
if __name__=='__main__':
    with Pool(6) as pool,open('runs.csv','w') as f:
        o=csv.writer(f);o.writerow('seed gap mode eligible binding foil mse contacts prefer_bounce ghost_mse energy moved correct_moved'.split())
        for rows in pool.imap(run,range(100,220)):o.writerows(rows);f.flush()
