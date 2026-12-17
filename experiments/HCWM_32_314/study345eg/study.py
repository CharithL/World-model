"""HCWM 3.45E-G. Learn contingent causal probing and repair."""
from pathlib import Path
import csv
import numpy as np
from network import rng,initial,fit,forward

I4=np.eye(4,dtype='f')
COSTS=np.array([.25,.75],dtype='f')
PRICES=np.array([0,1/64,1/32,1/16,1/8,1/4,1/2],dtype='f')
PROBES=('none','x','y')
FINAL=('keep','write_x','write_y')


def features(seed,w,x,y,ci,pi):
    g=rng(seed,0)
    pw,px,py=(g.permutation(4) for _ in range(3))
    raw=np.hstack((I4[pw[w]],I4[px[x]],I4[py[y]]))
    equal=np.column_stack((x==w,y==w,x==y)).astype('f')
    return np.hstack((raw,equal,np.eye(2,dtype='f')[ci],
                      np.eye(7,dtype='f')[pi]))


def final_reward(w,x,y,source,ci,action):
    xx=x.copy();yy=y.copy();cost=np.zeros(len(w),'f')
    wx=action==1;wy=action==2
    xx[wx]=w[wx];yy[wy]=w[wy];cost[wx|wy]=COSTS[ci[wx|wy]]
    memory=np.where(source==0,xx,yy)
    return (memory==w).astype('f')-cost


def signal(source,probe):
    return np.where(probe==0,2,(probe-1==source).astype(int))


def enumerate_states(seed,mode):
    w,x,y,ci,pi=np.indices((4,4,4,2,7)).reshape(5,-1)
    held=(w+2*x+y+ci+pi+seed)%4==0
    use=~held if mode=='train' else held if mode=='held' else np.ones(len(w),bool)
    return tuple(z[use] for z in (w,x,y,ci,pi,held))


def exploration(seed,mode):
    w,x,y,ci,pi,held=enumerate_states(seed,mode)
    state=np.repeat(np.arange(len(w)),18)
    source=np.tile(np.repeat([0,1],9),len(w))
    probe=np.tile(np.repeat([0,1,2],3),2*len(w))
    action=np.tile([0,1,2],6*len(w))
    z=[a[state] for a in (w,x,y,ci,pi,held)]
    w0,x0,y0,ci0,pi0,held0=z
    sig=signal(source,probe)
    reward=final_reward(w0,x0,y0,source,ci0,action)
    base=features(seed,w0,x0,y0,ci0,pi0)
    second=np.hstack((base,np.eye(3,dtype='f')[probe],np.eye(3,dtype='f')[sig]))
    first=features(seed,w,x,y,ci,pi)
    return dict(w=w,x=x,y=y,ci=ci,pi=pi,held=held,first=first,
                row_state=state,source=source,probe=probe,action=action,
                signal=sig,reward=reward,second=second)


def oracle_state(w,x,y,ci,pi):
    # Expected value before the hidden source is known.
    values=np.zeros((len(w),3),'f')
    for probe in range(3):
        if probe==0:
            action_values=np.zeros((len(w),3),'f')
            for source in (0,1):
                for action in range(3):
                    action_values[:,action]+=final_reward(
                        w,x,y,np.full(len(w),source),ci,
                        np.full(len(w),action))/2
            total=action_values.max(1)
        else:
            total=np.zeros(len(w),'f')
            for source in (0,1):
                best=np.full(len(w),-10.,'f')
                for action in range(3):
                    r=final_reward(w,x,y,np.full(len(w),source),ci,
                                   np.full(len(w),action))
                    best=np.maximum(best,r)
                total+=best/2
        values[:,probe]=total-(probe>0)*PRICES[pi]
    return values


def train(seed,root):
    data=exploration(seed,'train')
    # Q2 receives only the selected final action's realized reward.
    q2=fit(initial(seed,1,30),data['second'],data['action'],data['reward'],
           3600,seed,2)
    q2value=forward(q2,data['second'])
    target=q2value.max(1)-(data['probe']>0)*PRICES[data['pi'][data['row_state']]]
    q1x=data['first'][data['row_state']]
    q1=fit(initial(seed,3,24),q1x,data['probe'],target,3600,seed,4)
    table=fit_table(data)
    save_parameters(Path(root)/'weights'/f'seed{seed}.csv',q1,q2,table)
    return q1,q2,table


def fit_table(data):
    # Direct visible-state/probe/signal/action means. Missing held-out cells use
    # equality-pattern, cost, price, probe, signal and action means.
    w,x,y,ci,pi=[data[k][data['row_state']] for k in ('w','x','y','ci','pi')]
    state=(((((w*4+x)*4+y)*2+ci)*7+pi)*3+data['probe'])*3+data['signal']
    ix=state*3+data['action'];size=4*4*4*2*7*3*3*3
    count=np.bincount(ix,minlength=size)
    total=np.bincount(ix,weights=data['reward'],minlength=size)
    eq=(x==w).astype(int)*4+(y==w).astype(int)*2+(x==y).astype(int)
    pooled=((((((eq*2+ci)*7+pi)*3+data['probe'])*3+data['signal'])*3+data['action']))
    psize=8*2*7*3*3*3
    pcount=np.bincount(pooled,minlength=psize)
    ptotal=np.bincount(pooled,weights=data['reward'],minlength=psize)
    flat=((((ci*7+pi)*3+data['probe'])*3+data['signal'])*3+data['action'])
    fsize=2*7*3*3*3
    fcount=np.bincount(flat,minlength=fsize)
    ftotal=np.bincount(flat,weights=data['reward'],minlength=fsize)
    return (total/np.maximum(count,1),count,ptotal/np.maximum(pcount,1),
            ftotal/np.maximum(fcount,1))


def table_second(table,w,x,y,ci,pi,probe,sig,equality):
    full,count,pool,flat=table
    state=(((((w*4+x)*4+y)*2+ci)*7+pi)*3+probe)*3+sig
    eq=(x==w).astype(int)*4+(y==w).astype(int)*2+(x==y).astype(int)
    result=np.empty((len(w),3))
    for action in range(3):
        ix=state*3+action
        if equality:
            fallback=pool[((((((eq*2+ci)*7+pi)*3+probe)*3+sig)*3+action))]
        else:
            fallback=flat[(((((ci*7+pi)*3+probe)*3+sig)*3+action))]
        result[:,action]=np.where(count[ix]>0,full[ix],fallback)
    return result


def act_network(seed,q1,q2,w,x,y,ci,pi,source,mode='normal'):
    base=features(seed,w,x,y,ci,pi)
    probe=forward(q1,base).argmax(1)
    sig=signal(source,probe)
    if mode=='invert':
        sig=np.where(sig==2,2,1-sig)
    elif mode=='neutral':
        sig=np.full(len(sig),2)
    second=np.hstack((base,np.eye(3,dtype='f')[probe],np.eye(3,dtype='f')[sig]))
    action=forward(q2,second).argmax(1)
    return probe,action


def act_table(table,w,x,y,ci,pi,source,equality):
    n=len(w);best=np.empty((n,3))
    for probe in range(3):
        total=np.zeros(n)
        for source0 in (0,1):
            sig=signal(np.full(n,source0),np.full(n,probe))
            total+=table_second(table,w,x,y,ci,pi,np.full(n,probe),sig,equality).max(1)/2
        best[:,probe]=total-(probe>0)*PRICES[pi]
    probe=best.argmax(1)
    sig=signal(source,probe)
    action=table_second(table,w,x,y,ci,pi,probe,sig,equality).argmax(1)
    return probe,action


def trajectory(w,x,y,ci,pi,source,probe,action):
    return final_reward(w,x,y,source,ci,action)-(probe>0)*PRICES[pi]


def evaluate(seed,q1,q2,table):
    w,x,y,ci,pi,held=enumerate_states(seed,'all')
    # Pair the two source identities for every visible state.
    w=np.repeat(w,2);x=np.repeat(x,2);y=np.repeat(y,2)
    ci=np.repeat(ci,2);pi=np.repeat(pi,2);held=np.repeat(held,2)
    source=np.tile([0,1],len(w)//2)
    oracle_values=oracle_state(w[::2],x[::2],y[::2],ci[::2],pi[::2])
    oracle_probe=oracle_values.argmax(1)
    oracle=np.repeat(oracle_values.max(1),2)
    rows=[]
    policies={}
    policies['active']=act_network(seed,q1,q2,w,x,y,ci,pi,source)
    policies['inverted']=act_network(seed,q1,q2,w,x,y,ci,pi,source,'invert')
    policies['neutral']=act_network(seed,q1,q2,w,x,y,ci,pi,source,'neutral')
    # Passive neural policy uses the learned second stage with no signal.
    base=features(seed,w,x,y,ci,pi);none=np.zeros(len(w),int);nosig=np.full(len(w),2)
    passive_second=np.hstack((base,I3(none),I3(nosig)))
    policies['passive']=(none,forward(q2,passive_second).argmax(1))
    policies['flat_table']=act_table(table,w,x,y,ci,pi,source,False)
    policies['equality_table']=act_table(table,w,x,y,ci,pi,source,True)
    # Exact generic rule.
    gp=np.repeat(oracle_probe,2);gs=signal(source,gp)
    ga=np.empty(len(w),int)
    for i in range(len(w)):
        values=[final_reward(w[i:i+1],x[i:i+1],y[i:i+1],
                             source[i:i+1],ci[i:i+1],np.array([a]))[0]
                for a in range(3)]
        if gp[i]==0:
            # Hidden source remains unknown. Use passive expected action.
            values=[]
            for a in range(3):
                values.append(sum(final_reward(w[i:i+1],x[i:i+1],y[i:i+1],
                              np.array([s]),ci[i:i+1],np.array([a]))[0]
                              for s in (0,1))/2)
        ga[i]=int(np.argmax(values))
    policies['generic']=(gp,ga)
    # Content-only and always-probe controls.
    ca=np.where((x==w)|(y==w),0,np.where(COSTS[ci]<.5,1,0))
    policies['content']=(none,ca)
    ap=np.ones(len(w),int);aa=np.where(source==0,1,2)
    aa=np.where(np.where(source==0,x,y)==w,0,aa)
    policies['always_probe']=(ap,aa)
    for name,(probe,action) in policies.items():
        value=trajectory(w,x,y,ci,pi,source,probe,action)
        # Oracle is an expected value per source pair. Average comparisons use pairs.
        pair_value=value.reshape(-1,2).mean(1)
        pair_regret=oracle_values.max(1)-pair_value
        pair_held=held.reshape(-1,2)[:,0]
        row=dict(seed=seed,model=name,reward=pair_value.mean(),
                 regret=pair_regret.mean(),held_reward=pair_value[pair_held].mean(),
                 held_regret=pair_regret[pair_held].mean(),
                 optimal=(pair_regret<1e-7).mean(),
                 held_optimal=(pair_regret[pair_held]<1e-7).mean(),
                 probe_rate=(probe>0).mean(),
                 source_flip_accuracy=final_source_accuracy(
                     w,x,y,ci,source,probe,action))
        for pidx in (3,4,6):
            use=pi==pidx
            row['probe_p'+str(pidx)]=(probe[use]>0).mean()
        rows.append(row)
    return rows


def I3(value):
    return np.eye(3,dtype='f')[value]


def save_parameters(path,q1,q2,table):
    with path.open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['model','array','shape','row_major'])
        def emit(model,name,value,precision):
            text=' '.join(format(v,precision) for v in value.ravel())
            if precision=='.9g':
                assert np.array_equal(value.astype('f').ravel(),
                                      np.fromstring(text,dtype='f',sep=' '))
            out.writerow([model,name,'x'.join(map(str,value.shape)),text])
        for model,p in (('q1',q1),('q2',q2)):
            for name,value in p.items():emit(model,name,value,'.9g')
        for name,value in zip(('value','count','equality_pool','flat_pool'),table):
            emit('table',name,np.asarray(value),'.17g')


def final_source_accuracy(w,x,y,ci,source,probe,action):
    correct=np.empty(len(w),bool)
    for i in range(0,len(w),2):
        if probe[i]>0:
            for j in (i,i+1):
                values=[final_reward(w[j:j+1],x[j:j+1],y[j:j+1],
                                     source[j:j+1],ci[j:j+1],
                                     np.array([a]))[0] for a in range(3)]
                correct[j]=action[j]==int(np.argmax(values))
        else:
            values=[]
            for a in range(3):
                values.append(sum(final_reward(w[i:i+1],x[i:i+1],y[i:i+1],
                              np.array([s]),ci[i:i+1],np.array([a]))[0]
                              for s in (0,1))/2)
            best=int(np.argmax(values))
            correct[i]=action[i]==best
            correct[i+1]=action[i+1]==best
    return correct.mean()


def run_seed(args):
    seed,root=args
    q1,q2,table=train(seed,root)
    return evaluate(seed,q1,q2,table)
