"""E-J. Recurrent prediction, passive repair and paired active evaluation."""
import csv
from functools import lru_cache
import numpy as np
from network import rng,fit,forward,H

TRAIN_H=np.array([1/128,1/32,1/8])
HELD_H=np.array([1/64,1/16])
SELECTED=1/8
TIME=64
# The payoffs only depend on whether X and Y match W. Binary flags are
# independent Bernoulli(.25) under E-I. The DP integrates over all 128 states.
STATES=np.array([(w,x,y,c) for w in range(4) for x in range(4)
                 for y in range(4) for c in (.25,.75)],float)


def make_stream(seed,role,batch=64,time=TIME,hazards=TRAIN_H,probe_rate=None):
    g=rng(seed,role);hz=g.choice(np.asarray(hazards),batch)
    rates=(g.choice(np.array([.10,.25,.50]),batch) if probe_rate is None
           else np.full(batch,probe_rate))
    flips=g.random((batch,time))<hz[:,None]
    flips[:,0]=g.integers(2,size=batch)
    y=(np.cumsum(flips,axis=1)%2).astype(float)
    mask=(g.random((batch,time))<rates[:,None]).astype(float)
    x=np.zeros((batch,time,3));x[:,:,0]=hz[:,None]*8
    x[:,1:,1]=mask[:,:-1];x[:,1:,2]=mask[:,:-1]*(2*y[:,:-1]-1)
    return x,y,mask


def train_batch(seed,step,batch=64,time=TIME):
    return make_stream(seed,step,batch,time)


def reward_batch(seed,step):
    # Same history, with training supervision from selected-action feedback
    # released at episode end. Discard uninformative outcomes.
    x,y,_=train_batch(seed,step)
    g=rng(seed,step+30000);s=g.integers(128,size=y.shape)
    a=g.integers(3,size=y.shape)
    left,right,c=features(s)
    rx=np.where(a==1,1.,left)-(a!=0)*c
    ry=np.where(a==2,1.,right)-(a!=0)*c
    observed=np.where(y==1,ry,rx)
    return x,(observed==ry).astype(float),(rx!=ry).astype(float)


def age_data(x):
    t=np.arange(x.shape[1])
    seen=np.maximum.accumulate(np.where(x[:,:,1]>0,t,-1),axis=1)
    age=np.where(seen>=0,t-seen+1,0)
    sign=np.take_along_axis(x[:,:,2],seen.clip(min=0),axis=1)
    return age,np.where(age>0,sign,0.)


def table_fit(seed):
    n=np.zeros((3,9));k=n.copy()
    for step in range(1,601):
        x,y,m=train_batch(seed,step)
        age,sg=age_data(x)
        key=(np.searchsorted(TRAIN_H,x[:,:,0]/8)*9+4+
             np.where(age<=4,age*sg,0).astype(int)).ravel()
        n+=np.bincount(key,weights=m.ravel(),minlength=27).reshape(3,9)
        k+=np.bincount(key,weights=(y*m).ravel(),minlength=27).reshape(3,9)
    return (k+1)/(n+2)


def features(s):
    w,x,y,c=np.moveaxis(STATES[s],-1,0)
    return (w==x)*1.,(w==y)*1.,c


def payoff(q,s):
    u,v,c=features(s)
    keep=u+(v-u)*q
    return np.stack([keep,(1-q)+v*q-c,u*(1-q)+q-c],axis=-1)


def repair(q,s):
    return np.argmax(payoff(q,s),axis=-1)


def passive(seed,p,pr,table,h,role):
    x,y,m=make_stream(seed,role,4096,hazards=[h],probe_rate=.20)
    age,sg=age_data(x)
    b=np.full(len(x),.5);true=np.zeros_like(y)
    for t in range(TIME):
        true[:,t]=b
        b=h+(1-2*h)*np.where(m[:,t],y[:,t],b)
    exact=.5+.5*sg*(1-2*h)**age
    assert np.max(abs(exact-true))<1e-13
    s=rng(seed,role+5000).integers(128,size=y.shape).ravel()
    value=payoff(true.ravel(),s);best=value.max(1)
    def regret(q):
        a=repair(q.ravel(),s)
        return float(np.mean(best-value[np.arange(len(a)),a]))
    q=forward(p,x)[0]
    # Feed identical streams through separately named external channels.
    ext=np.zeros_like(x);ext[:,:,0]=8*h
    ext[:,1:,1]=m[:,:-1];ext[:,1:,2]=np.where(m[:,:-1],2*y[:,:-1]-1,0)
    external=forward(p,ext)[0]
    assert np.array_equal(q,external)
    mem=np.full_like(q,.5)
    blind=np.full(len(x),.5);blind_out=np.empty_like(q)
    for t in range(TIME):
        blind_out[:,t]=blind
        blind=h+(1-2*h)*blind  # No feedback yet, no probe signals.
    inv=x.copy();inv[:,:,2]*=-1
    ti=np.argmin(abs(TRAIN_H-h))
    fitted=table[ti,4+np.where(age<=4,age*sg,0).astype(int)]
    return dict(hazard=h,mae=float(abs(q-true).mean()),regret=regret(q),
                last_bit_regret=regret(.5+.5*sg),exact_regret=regret(exact),
                window4_regret=regret(np.where(age<=4,exact,.5)),
                fitted_regret=regret(fitted),delayed_rnn_regret=regret(forward(pr,x)[0]),
                memoryless_regret=regret(mem),reward_only_regret=regret(blind_out),
                external_regret=regret(external),inverted_regret=regret(forward(p,inv)[0]),
                neutral_regret=regret(forward(p,x,reset=True)[0]))


def step(p,state,h,sign):
    x=np.column_stack((np.full(len(sign),8*h),abs(sign),sign))
    a=np.tanh(x@p['X']+state@p['R']+p['b'])
    return a,1/(1+np.exp(-(a@p['O']+p['d'][0])))


def donor(p):
    # Exchange recipient states after the probe, with common future inputs.
    state,_=step(p,np.zeros((2,H)),SELECTED,np.array([-1.,1.]))
    swapped=state[::-1].copy()
    for _ in range(2):
        state,q=step(p,state,SELECTED,np.zeros(2))
        swapped,r=step(p,swapped,SELECTED,np.zeros(2))
    assert np.allclose(q,r[::-1])
    s=np.arange(128)
    return float(q[1]-q[0]),float((repair(q[0],s)!=repair(r[0],s)).mean())


@lru_cache(None)
def planner(h,price):
    # Exact DP on reachable beliefs plus interpolation for neural estimates.
    age=np.arange(1,TIME+2)
    low=.5-.5*(1-2*h)**age
    grid=np.r_[low,.5,1-low[::-1]]
    s=np.arange(128)
    rew=payoff(grid[:,None],s).max(2)
    v0=payoff(0.,s).max(1);v1=payoff(1.,s).max(1)
    oracle=(1-grid[:,None])*v0+grid[:,None]*v1
    values=np.zeros((TIME+1,len(grid)))
    for t in range(TIME-1,-1,-1):
        v=values[t+1]
        wait=np.interp(h+(1-2*h)*grid,grid,v)
        test=(1-grid)*v[0]+grid*v[-1]
        values[t]=np.maximum(rew+wait[:,None],oracle-price+test[:,None]).mean(1)
    return grid,values


def rollout(seed,p,pr,table,h,price,swap,role,n=2048):
    grid,values=planner(h,price)
    g=rng(seed,role)
    flips=g.random((TIME,n))<h;flips[0]=g.integers(2,size=n)
    src=np.cumsum(flips,axis=0)%2
    s=g.integers(128,size=(TIME,n))
    if swap:
        src=1-src
        s=(s//32)*32+(s//2%4)*8+(s//8%4)*2+s%2
    methods=('neural','bayes','fitted','delayed_rnn','interval3','blind','service')
    j=len(methods);last=np.zeros((j,n));age=np.zeros((j,n),int)
    state=np.zeros((3,n,H));prev=np.zeros((j,n))
    rewards=np.zeros((j,n));probes=np.zeros((j,n));disagree=0
    ti=np.argmin(abs(TRAIN_H-h))
    for t in range(TIME):
        qs=.5+.5*last*(1-2*h)**age
        qs[2]=table[ti,4+np.where(age[2]<=4,age[2]*last[2],0).astype(int)]
        qs[5]=.5
        for k,(i,params) in enumerate([(0,p),(3,pr),(6,p)]):
            state[k],qs[i]=step(params,state[k],h,prev[i])
        v=values[t+1];q=qs
        wait=np.interp(h+(1-2*h)*q,grid,v)
        now=payoff(q,s[t]).max(2)
        a0=payoff(0.,s[t]).max(1);a1=payoff(1.,s[t]).max(1)
        buy=(1-q)*(a0+v[0])+q*(a1+v[-1])-price>now+wait+1e-12
        buy[4]=t%3==0
        buy[5]=(a0+a1)*.5-price>now[5]+1e-12
        observed=np.where(buy,src[t],q)
        a=repair(observed,s[t])
        u,vv,c=features(s[t])
        correct=np.where(src[t],np.where(a==2,1.,vv),np.where(a==1,1.,u))
        gain=correct-(a!=0)*c-buy*price
        # Re-evaluate the external router with an indexed lookup.
        service=np.stack([np.where(a[6]==1,1.,u),np.where(a[6]==2,1.,vv)])
        gain[6]=service[src[t],np.arange(n)]-(a[6]!=0)*c-buy[6]*price
        disagree+=int(((a[0]!=a[6])|(buy[0]!=buy[6])|(gain[0]!=gain[6])).sum())
        rewards+=gain;probes+=buy
        prev=np.where(buy,2*src[t]-1.,0.)
        last=np.where(buy,prev,last);age=np.where(buy,1,age+1)
    assert disagree==0
    out=dict(seed=seed,hazard=h,price=price,swap=int(swap),role=role,
             dp=values[0,len(grid)//2]/TIME,service_mismatch=disagree)
    for i,name in enumerate(methods):
        out[name]=rewards[i].mean()/TIME;out[name+'_rate']=probes[i].mean()/TIME
    out['bayes_minus_neural_se']=np.std((rewards[1]-rewards[0])/TIME,ddof=1)/n**.5
    return out


def run_seed(seed):
    p,trace=fit(seed,train_batch)
    pr,tr=fit(seed,reward_batch)
    table=table_fit(seed)
    detail=[passive(seed,p,pr,table,h,1000+i) for i,h in enumerate([SELECTED,*HELD_H])]
    delta,action=donor(p)
    rows=[]
    for split,part in [('selected',detail[:1]),('held',detail[1:])]:
        r={k:np.mean([d[k] for d in part]) for k in part[0] if k!='hazard'}
        rows.append(dict(seed=seed,split=split,**r,intervention_normal_regret=r['regret'],
                         donor_separation=delta,donor_action_change=action))
    active=[rollout(seed,p,pr,table,h,c,swap,role) for h,c,swap,role in
            [(1/8,.25,False,8001),(1/8,.25,True,8001),(1/16,.1875,False,8002),
             (1/64,.3125,False,8003),(1/8,.1875,False,8004)]]
    weights=[];loss=[]
    for name,params,l in [('primary',p,trace),('reward',pr,tr),('history',{'table':table},[])]:
        weights.extend(dict(seed=seed,model=name,key=k,values=' '.join(map(str,v.ravel())))
                       for k,v in params.items())
        loss.extend(dict(seed=seed,model=name,step=t,loss=value) for t,value in l)
    return [rows,[dict(seed=seed,**d) for d in detail],active,weights,loss]
