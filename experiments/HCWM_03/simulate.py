"""HCWM 0.3. Python 3.10+, NumPy. All randomness is seeded."""
import numpy as np, csv
from itertools import product
from collections import defaultdict
D=np.array([[1,0],[-1,0],[0,1],[0,-1]])
A=np.array(list(product(range(4),repeat=2)))
def views(x,delta):
    i,j=4+np.asarray(delta)
    return x[:,i-2:i+3,j-2:j+3]
def sample(r,n,code,flip=False):
    # Independent 9x9 patches. Draw central 5x5 sensory frame plus margin.
    occupied=r.random((n,9,9))<.55
    v=r.integers(2,size=occupied.shape); s=r.integers(2,size=v.shape)
    # +/- 1 outcomes based on combination. Identifiers stay in simulator.
    y=occupied*(1-2*(v!=s).astype(int))
    raw=code[0][v]*occupied[...,None]
    odor=code[1][s^int(flip)]*occupied[...,None]
    blur=sum(np.roll(odor,d,(1,2)) for d in D)
    x=np.concatenate([raw,odor+.12*blur],axis=-1)
    x+=r.normal(0,0,x.shape)
    return x,y,occupied*(1+2*v+s)
def movement(pre,post,act):
    # Winner among four possible translations by overlapping visual agreement.
    scores=[]
    for d in D:
        i,j=d
        u=post[:,max(-i,0):5-max(i,0),max(-j,0):5-max(j,0),:6]
        v=pre[:,max(i,0):5-max(-i,0),max(j,0):5-max(-j,0),:6]
        scores.append(((u-v)**2).mean((1,2,3)))
    errors=np.array(scores).T
    return D[np.array([errors[act==a].mean(0).argmin() for a in range(4)])]
def encode(x,w):
    z=x.reshape(-1,x.shape[-1])
    return (2*z@w.T-(w*w).sum(1)).argmax(1).reshape(x.shape[:-1])
def prototypes(r,x,k=10):
    z=x.reshape(-1,x.shape[-1])
    w=z[r.choice(len(z),k,replace=False)].copy()
    start=w.copy()
    # Competitive Hebbian updates with decay of the winning prototype.
    for a in z[r.permutation(len(z))[:5000]]:
        j=((w-a)**2).sum(1).argmin()
        w[j]+=.06*(a-w[j])
    return start,w
def read(x,delta):
    return x[np.arange(len(x)),2+delta[:,0],2+delta[:,1]]
def outcomes(z,step,reward,k):
    # One-step eligibility: remember which presynaptic winner predicted the landing.
    t=read(z,step)
    return (np.eye(3)[reward+1].T@np.eye(k)[t]+1).T/(np.bincount(t,minlength=k)[:,None]+3)
def plan(x,steps):
    i=steps[A[:,0]];j=i+steps[A[:,1]]
    return x[:,2+i[:,0],2+i[:,1]],x[:,2+j[:,0],2+j[:,1]]
def purity(z,labels):
    return sum(np.bincount(labels[z==i]).max() for i in np.unique(z))/z.size
def simulate(seed,n=512,test=400):
    r=np.random.default_rng(seed)
    code=np.array([[r.permutation([0.,0.,0.,1.,1.,1.]) for _ in range(1)] for _ in range(2)])
    code=np.concatenate([code,1-code],1)
    steps=r.permutation(D)
    x,y,labels=sample(r,n,code)
    act=r.integers(4,size=n); delta=steps[act]
    obs=views(x,[0,0]).copy();obs+=r.normal(0,.22,obs.shape);reward=read(views(y,[0,0]),delta)
    post=np.empty_like(obs)
    for a in range(4):post[act==a]=views(x[act==a],steps[a])
    post+=r.normal(0,.22,post.shape)
    learned=movement(obs,post,act)
    wrong=np.roll(learned,1,axis=0)
    init,w=prototypes(r,obs)
    variants=[('both',slice(None),w,learned),('frozen',slice(None),init,learned),
              ('wrong_motor',slice(None),w,wrong)]
    for name,s in [('vision',slice(0,6)),('odor',slice(6,None))]:
        variants.append((name,s,prototypes(r,obs[...,s])[1],learned))
    for mode in ['fresh','odor_swap']:
        # Paired sensory shift with same hidden maps and noise.
        tx,ty,tl=map(lambda x:views(x,[0,0]),sample(np.random.default_rng(seed+99999),test,code,mode=='odor_swap'))
        tx+=np.random.default_rng(seed+50000).normal(0,.22,tx.shape)
        first,last=plan(ty,steps)
        value=first+last
        noise=r.random(value.shape)*1e-8
        for name,s,b,h in variants+[('random',None,None,learned),('oracle',None,None,learned),('linear',None,None,learned)]:
            pu=np.nan
            if b is not None:
                z=encode(obs[...,s],b);tz=encode(tx[...,s],b)
                pu=purity(tz,tl)
                dist=outcomes(z,h[act],reward,len(b))[tz]
                pred=dist[:,:, :,2]-dist[:,:,:,0]
            elif name=='linear':
                # Linear least squares baseline with a bias.
                train=np.column_stack([read(obs,learned[act]),np.ones(n)])
                beta=np.linalg.lstsq(train,reward,rcond=None)[0]
                pred=np.clip(tx@beta[:-1]+beta[-1],-1,1)
            elif name=='random':pred=np.zeros_like(ty)
            else:pred=ty
            p,q=plan(pred,h)
            choice=(p+q+noise).argmax(1)
            ix=np.arange(test),choice
            yield [seed,mode,name,abs(q-last).mean(),value[ix].mean(),((first[ix]<0)+(last[ix]<0).astype(float)).mean()/2,pu,np.all(h==steps,1).mean()]
def main():
    rows=[row for seed in range(40) for row in simulate(seed)]
    cols=['seed','condition','agent','endpoint_MAE','route_reward','danger_rate','purity','motor_accuracy']
    with open('runs.csv','w') as f:
        o=csv.writer(f);o.writerow(cols);o.writerows(rows)
    g=defaultdict(list)
    for _,mode,name,*m in rows:g[mode,name].append(m)
    idx=np.random.default_rng(404).integers(40,size=(5000,40))
    with open('summary.csv','w') as f:
        o=csv.writer(f);o.writerow(['condition','agent']+[a+b for a in cols[3:] for b in ('','_lo','_hi')])
        for key,arr in g.items():
            z=np.array(arr)
            ci=np.percentile(z[idx].mean(1),[2.5,97.5],0)
            o.writerow([*key,*np.vstack((z.mean(0),ci)).T.flat])
            print(key,np.round(z.mean(0),4))
        for key in ['frozen','linear','random','wrong_motor']:
            diff=np.array(g['fresh','both'])[:,1]-np.array(g['fresh',key])[:,1]
            print('reward gain over',key,diff.mean(),np.percentile(diff[idx].mean(1),[2.5,97.5]))
if __name__=='__main__':main()
