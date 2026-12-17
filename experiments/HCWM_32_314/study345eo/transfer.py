"""E-O neural score prediction against trained and analytic alternatives."""
import numpy as np
import csv
import hashlib
import sys
from itertools import permutations,product
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

P=np.array(list(permutations(range(4))))
B=np.array(list(product((2,7),repeat=4)))
I=np.eye(4,dtype=int)
PHI=np.column_stack((np.ones(4,dtype=int),I))
TRIP=np.array(list(permutations(range(4),3)))
RATES=np.array([15,30,45])
SEEDS=range(700,716)


def rng(s,r):
    return np.random.default_rng([34515,s,r])


def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)


def generate(p,b,u,t,rate):
    # Score units are thousandths after the update.
    n=len(u);j=np.arange(n)
    theta=np.zeros((n,5,4),dtype=int)
    theta[:,1:]=I[P[p]]*B[b,:,None]
    pre=PHI@theta
    resid=10*I[t]-pre[j,u]
    learnt=100*theta+rate[:,None,None]*PHI[u,:,None]*resid[:,None,:]
    scores=PHI@learnt
    assert ((scores==scores.max(2,keepdims=True)).sum(2)==1).all()
    return pre,scores.argmax(2)


def signals(pre,m,u,t,rate):
    j=np.arange(len(m))
    return np.column_stack((pre[j,m]/10,pre[j,u]/10,I[t],rate/30))


def init(g):
    return dict(A=g.normal(0,.23,(13,24)),b=np.zeros(24),
                C=g.normal(0,.22,(24,4)),d=np.zeros(4))


def lossgrad(net,x,y):
    h=np.tanh(x@net['A']+net['b'])
    z=h@net['C']+net['d']
    q=np.exp(z-z.max(1,keepdims=True));q/=q.sum(1,keepdims=True)
    loss=-np.log(q[np.arange(len(x)),y]).mean()
    dz=(q-I[y])/len(y)
    dh=(dz@net['C'].T)*(1-h*h)
    return loss,dict(A=x.T@dh,b=dh.sum(0),C=h.T@dz,d=dz.sum(0))


def check_gradient():
    g=rng(999,0);p=init(g)
    x=g.normal(size=(9,13));y=g.integers(4,size=9)
    _,gr=lossgrad(p,x,y)
    for key,v in p.items():
        for j in g.choice(v.size,min(v.size,10),replace=False):
            old=v.flat[j]
            v.flat[j]=old+1e-5;hi=lossgrad(p,x,y)[0]
            v.flat[j]=old-1e-5;lo=lossgrad(p,x,y)[0]
            v.flat[j]=old
            assert abs((hi-lo)/2e-5-gr[key].flat[j])<1e-6


def predict(net,x):
    return (np.tanh(x@net['A']+net['b'])@net['C']+net['d']).argmax(1)


def keys(pre,m,u,t,rate):
    j=np.arange(len(m));a=pre[j,m];b=pre[j,u]
    ri=np.abs(rate[:,None]-RATES).argmin(1)
    return ((((ri*2+(a.max(1)==7))*2+(b.max(1)==7))*2+(a.argmax(1)==t))*2+
            (b.argmax(1)==t))


def train(s,ps,bs):
    net=init(rng(s,1));g=rng(s,2)
    mt={k:np.zeros_like(v) for k,v in net.items()}
    vt={k:np.zeros_like(v) for k,v in net.items()}
    count=np.zeros((48,2),int);win=count.copy()
    log=[];j=np.arange(128)
    for k in range(1,1201):
        p=g.choice(ps,128);b=g.choice(bs,128)
        m,_,u=TRIP[g.integers(24,size=128)].T
        t=g.integers(4,size=128);rate=g.choice(RATES,128)
        pre,post=generate(p,b,u,t,rate);truth=post[j,m]
        key=keys(pre,m,u,t,rate);choice=g.integers(2,size=128)
        selected=np.where(choice,t,P[p,m])
        np.add.at(count,(key,choice),1)
        np.add.at(win,(key,choice),(selected==truth).astype(int))
        loss,grad=lossgrad(net,signals(pre,m,u,t,rate),truth)
        if k==1 or k%100==0:log.append(dict(seed=s,step=k,loss=loss))
        for name in net:
            mt[name]=.9*mt[name]+.1*grad[name]
            vt[name]=.999*vt[name]+.001*grad[name]**2
            lr=.008 if k<=900 else .002
            net[name]-=lr*(mt[name]/(1-.9**k))/(np.sqrt(vt[name]/(1-.999**k))+1e-8)
    assert all(np.isfinite(v).all() for v in net.values())
    return net,count,win,log


def evaluate(s,net,table,ps,bs,rates,label):
    ip,it,ic,ir,ib=np.indices((len(ps),24,4,len(rates),len(bs))).reshape(5,-1)
    m,w,u=TRIP[it].T
    p=ps[ip];b=bs[ib];t=ic;rate=np.array(rates)[ir]
    j=np.arange(len(m))
    pre,post=generate(p,b,u,t,rate)
    truth=post[j,m];other=post[j,w];old=P[p,m]
    q=predict(net,signals(pre,m,u,t,rate))
    r=predict(net,signals(pre,w,u,t,rate))
    def simple(token):
        return np.where(table[keys(pre,token,u,t,rate)],t,P[p,token])
    f=simple(m);fw=simple(w)
    changed=truth!=old
    public=I[truth].reshape(-1,len(bs),4).mean(1).max(1).mean()
    forward=100*pre[j,m]+rate[:,None]*(10*I[t]-pre[j,u])
    assert np.array_equal(forward.argmax(1),truth)
    flip=b^(1<<(3-m))
    newpre,newpost=generate(p,flip,u,t,rate)
    qswap=predict(net,signals(newpre,m,u,t,rate))
    actual=newpost[j,m]
    external=[]
    for profile in B:
        ext=I[P[p]]*profile[None,:,None]
        external.append((predict(net,signals(ext,m,u,t,rate))==truth).mean())
    should=truth!=other;write=q!=r
    regret=np.where(should&~write,.75,np.where(~should&write,.25,0.))
    return dict(seed=s,panel=label,n=len(j),changed_n=int(changed.sum()),
        accuracy=(q==truth).mean(),changed=(q[changed]==truth[changed]).mean(),
        stable=(q[~changed]==truth[~changed]).mean(),public=public,external=np.mean(external),
        repeat=(old==truth).mean(),target=(t==truth).mean(),flip=(qswap==actual).mean(),
        off_target=(newpost[j,w]!=other).mean(),repair=(write==should).mean(),
        regret=regret.mean(),table=(f==truth).mean(),table_repair=((f!=fw)==should).mean(),
        exact=(forward.argmax(1)==truth).mean())


def run(s):
    g=rng(s,0);order=g.permutation(24);pairs=g.permutation(8)
    profile=np.concatenate([np.array([x,15-x]) for x in pairs])
    net,n,win,trace=train(s,order[6:],profile[4:])
    table=(win/np.maximum(n,1)).argmax(1)
    panels=[evaluate(s,net,table,order[:6],profile[:4],rates,name)
            for rates,name in [(RATES,'held'),([23],'rate23'),([40],'rate40')]]
    panels.append(evaluate(s,net,table,order[6:12],profile[4:8],RATES,'familiar'))
    d=panels[0];new=panels[1:3]
    flags=[d['accuracy']>=.95,d['changed']>=.90,d['stable']>=.95,
           d['accuracy']-d['public']>=.12,d['accuracy']-d['external']>=.12,
           d['flip']>=.95 and d['off_target']==0,
           d['repair']>=.95 and d['regret']<=.025,
           min(d['table'],d['table_repair'])>=.99,
           all(x['accuracy']>=.90 and x['changed']>=.80 for x in new),
           all(x['regret']<=.04 for x in new),
           all(x['exact']==1 for x in panels),d['table']>=d['accuracy']-.01]
    pars={**net,'permutations':order,'profiles':profile,'count':n,'win':win,'table':table}
    weights=[dict(name=k,shape=' '.join(map(str,v.shape)),values=' '.join(map(str,v.ravel())))
             for k,v in pars.items()]
    return panels,trace,weights,flags


def main(out,workers):
    out.mkdir(parents=True,exist_ok=False)
    check_gradient();print('gradient check passed')
    rows=[];loss=[];checks=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for s,(panels,trace,weights,flags) in zip(SEEDS,pool.map(run,SEEDS)):
            print('seed',s,'held',panels[0]['accuracy'],'change',panels[0]['changed'])
            rows.extend(panels);loss.extend(trace);checks.append(flags)
            save(out/f'parameters{s}.csv',weights)
            save(out/'scores.csv',rows);save(out/'trace.csv',loss)
    decisions=[]
    names='held changed stable public_gain external_gain margin_flip repair fitted new_rates new_repair forward small_sufficient'.split()
    for j,name in enumerate(names):
        need=16 if j in (7,10) else 12
        n=int(np.array(checks)[:,j].sum())
        decision='PASS' if n>=need else 'FAIL'
        print(j+1,name,n,decision)
        decisions.append(dict(id=j+1,criterion=name,passed=n,required=need,decision=decision))
    save(out/'checks.csv',decisions)
    summary=[]
    for panel in ['held','rate23','rate40','familiar']:
        group=[r for r in rows if r['panel']==panel]
        summary.append(dict(panel=panel,**{k:np.mean([r[k] for r in group]) for k in rows[0]
                                           if k not in ('seed','panel')}))
    save(out/'summary.csv',summary)
    with (out/'manifest.sha256').open('w') as f:
        for p in sorted(out.glob('*.csv')):
            print(hashlib.sha256(p.read_bytes()).hexdigest(),' '+p.name,file=f)
    print('manifest',hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]),int(sys.argv[2]))
