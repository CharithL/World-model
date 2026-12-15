"""Selection, frozen policy behavior and interventions on memory."""
import numpy as np
from network import H, step, history, forecast
from data import key, action_error, update, emissions


def screen(z,net):
    """No label or feature identities. Score held-out association with signed residual."""
    h = history(net,z.core[:,:12],z.a[:,:12],z.e[:,:12])
    residual = z.e[:,12]-forecast(net,h,z.core[:,12])[:,0]
    group = z.core[:,12]
    assert not z.a.any() and len(group)==8192
    scores,raw,conditional = [],[],[]
    for x in z.x[:,:,12]:
        # Same 2x4 Pearson statistic up to a common factor for binary outcomes.
        y = z.e[:,12]
        diff = np.bincount(x,weights=y-y.mean(),minlength=4)
        raw.append((diff**2/np.maximum(1,np.bincount(x,minlength=4))).sum())
        for target,store in [(residual,scores),(y,conditional)]:
            pos = 4*group+x
            idx = pos[:4096]
            mean = np.bincount(idx,weights=target[:4096],minlength=64)/(
                8+np.bincount(idx,minlength=64))
            c = mean.reshape(16,4)
            c = (c-c.mean(1,keepdims=True)).ravel()
            v = c[pos[4096:]]*target[4096:]
            store.append(v.mean()*np.sqrt(len(v))/max(1.e-12,v.std(ddof=1)))
    return np.array(scores),int(np.argmax(raw)),int(np.argmax(conditional))


def losses(z,net,keys):
    h = np.zeros((len(keys),H))
    v = np.zeros(len(h))
    for d,a,e in zip(keys.T,z.a.T,z.e.T):
        row = 3*d+a
        y = np.einsum('ij,ij->i',h,net[2][row])+net[3][row]
        v += np.logaddexp(0,y)-e*y
        h = step(net,h,d,a,e)
    return v/keys.shape[1]


def net_score(s,choice):
    return .5*((1-2*(choice[s==1]==2).astype(float)).mean()+
               (1-2*(choice[s==2]==1).astype(float)).mean())


def classify(h,net,k,supervised=False):
    if supervised:
        p = h @ net[2].T + net[3]
        return 1+(p[:,2]>p[:,1])
    q = forecast(net,h,k)
    return 1+(q[:,2]<q[:,1])


def predict(z,net,name,pick,wipe=False):
    use = key(z,name,pick)[:,:12]
    qname = 'candidate' if name.startswith('swap_') else name
    qkey = key(z,qname,pick)[:,12]
    h = history(net,use,z.a[:,:12],z.e[:,:12])
    if wipe:
        h.fill(0)
    c = classify(h,net,qkey,name=='supervised')
    return net_score(z.s[:,12],c),h


def simple(z):
    d,e,s = z.d[:,:12],z.e[:,:12],z.s[:,12]
    out = {}
    for cutoff,label in [(0,'zero'),(1,'short')]:
        out[label]=net_score(s,1+~((d<=cutoff)&(e==1)).any(1))
    # High-delay covariance rule from the 2.2A calibration.
    high,three = d[:,:11]>=2,d[:,:11]==3
    hh = high.sum(1)
    stat = (three*e[:,:11]).sum(1)*hh-three.sum(1)*(high*e[:,:11]).sum(1)
    out['high']=net_score(s,1+(stat>0))
    p = emissions(1.)
    b = np.full((len(d),3),1/3,np.float32)
    for k,f in zip(d.T,e.T):
        b=update(b,p[k,0],f)
    out['map2']=net_score(s,1+(b[:,2]>b[:,1]))
    return out


def inspect_units(rank_z,test_z,net,untrained,pick,rng):
    """Use disjoint labeled rank data for the audit. Never update the policy."""
    def features(model,z):
        return predict(z,model,'candidate',pick)[1]
    r,y=rank_z.s[:,12],test_z.s[:,12]
    def probe(x,h):
        a=x[r>0]
        center = a.mean(0)
        a=a-center
        t=2.*(r[r>0]==2)-1
        weights=np.linalg.solve(a.T@a+np.eye(H),a.T@t)
        score=net_score(y,1+((h-center)@weights>0))
        ranking=np.abs(a.T@(t-t.mean()))/np.maximum(a.std(0),1.e-12)
        return score,np.argsort(-ranking,kind='stable')[:4]
    h=features(net,test_z)
    dec,top=probe(features(net,rank_z),h)
    un,_=probe(features(untrained,rank_z),features(untrained,test_z))
    q=key(test_z,'candidate',pick)[:,12]
    # Resample from a different history with the same final delay and outcome.
    # Same donor and same number of units in each targeted/random pair.
    strata=2*test_z.d[:,11]+test_z.e[:,11]
    base=net_score(y,classify(h,net,q))
    targeted,random=[],[]
    for j in range(16):
        donor=np.empty(len(h),int)
        for gr in np.unique(strata):
            ix=rng.permutation(np.where(strata==gr)[0])
            assert len(ix)>1
            donor[ix]=np.roll(ix,1)
        for ids,store in [(top,targeted),(rng.choice(H,4,replace=False),random)]:
            alt=h.copy()
            alt[:,ids]=h[donor][:,ids]
            store.append(base-net_score(y,classify(alt,net,q)))
    return dict(probe=dec,untrained_probe=un,target_loss=np.mean(targeted),
                random_loss=np.mean(random),top_units='-'.join(map(str,top)))


def live(z,u,b,scale,name,net=None,pick=None):
    d,s=z.d,z.s
    n,t=d.shape
    oracle=name=='bayes'
    if net is not None:
        currently = 'candidate' if name.startswith('swap_') else name
        read_key=key(z,currently,pick)
        write_key=key(z,name,pick)
        h=np.zeros((n,H))
    if oracle:
        em=emissions(scale)
        belief=np.full((n,3),1/3,np.float32)
    energy=np.full(n,20.,np.float32)
    steps=np.zeros(n,int)
    a=np.zeros(n,int)
    healthy=bought=0
    for j in range(t):
        if oracle:
            risk = (em[d[:,j]]*belief[:,None,:]).sum(axis=2)
        elif net is not None:
            risk=forecast(net,h,read_key[:,j])
        if oracle or net is not None:
            price=np.array([0,.8,.8],np.float32)
            a=np.argmax((1-risk)*np.float32(.6)-risk*np.float32(3.5)-price,axis=1)
        err=action_error(s[:,j],d[:,j],a,u[:,j],b[:,j],scale)
        active=energy>0
        steps+=active
        ok=active&(s[:,j]==0)
        healthy+=ok.sum()
        bought+=np.count_nonzero(ok&(a!=0))
        change=np.where(err,np.float32(-3.5),np.float32(.6))-(a!=0)*np.float32(.8)
        energy[active]+=change[active]
        if oracle:
            belief=update(belief,em[d[:,j],a],err)
        elif net is not None:
            h=step(net,h,write_key[:,j],a,err)
        elif name=='cycle':
            a=(a+err)%3
        else:
            assert name=='accept'
    return steps,bought/healthy
