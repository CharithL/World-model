"""Forecast competition on observed tokens. No time, regime or fault inputs."""
from io import BytesIO
from pathlib import Path
import zipfile
import numpy as np
from study337.learn import beliefs,empirical
from study337.world import grids,index
from .design import H,P,COST,SAFE,FEES,BASELINE,RUNS,STEPS,PANELS

METHODS = ('adaptive','count','direct','no_random','frozen','never','fixed_mix','swap')
LEVELS = 100
HAZARD = .001
EXPLORE = .06
DIRECT_RATE = .04


def archive(seed):
    first = seed//5*5
    path = Path('study337/results')/f'seeds{first:02}-{first+4:02}.zip'
    with zipfile.ZipFile(path) as z:
        with np.load(BytesIO(z.read(f'model{seed:02}.npz'))) as saved:
            j = saved['selected'].item()
            learned = beliefs(saved['priors'][j],saved['emissions'][j],saved['reward'])[0]
            count = empirical(saved['tally_n'],saved['tally_s'])
    return learned,count,BASELINE


def tables(model,tally):
    # Both candidate buttons are evaluated as potential memory tests.
    # Each has its own online support for using that forecast.
    pre,prob,post = model
    full = post[:,0]
    freq = prob[:,0]
    ix = index(grids(H),H,tally)
    k = index(grids(P),P,tally)
    pre = np.column_stack([pre,np.full(len(pre),SAFE)])
    full = np.concatenate([full,np.full((*full.shape[:2],1),SAFE)],axis=2)
    base = pre-FEES
    z = np.arange(LEVELS+1)[:,None,None,None]/LEVELS
    returns = (1-z)*pre[None,:,None,:]+z*full[None,:,:,:]-FEES
    gain,select,skip,best = [],[],[],[]
    for size in (3,4):
        fallback = base[:,:size]
        choice = returns[:,:,:,:size]
        action = choice.argmax(3)
        v = (choice.max(3)*freq[None,:,:]).sum(2)-COST
        gain.append((v-fallback.max(1))[:,ix])
        select.append(action[:,ix][:,:,k])
        skip.append(fallback.argmax(1)[ix])
        best.append(fallback.max(1)[ix])
    return (np.stack(gain),np.stack(select),np.stack(skip),np.stack(best),
            pre[ix],full[ix][:,k])


def roll(data,seed):
    laws = archive(seed)
    gain,choose,skip,best,pre,post = [np.stack(v) for v in zip(*[
        tables(model,j==1) for j,model in enumerate(laws)])]
    # Independent online states per lifetime, policy and world.
    family = np.array([0,1,0,0,0,0,2,0])[:,None]
    panels = np.repeat(np.arange(len(PANELS)),RUNS)
    local = np.tile(np.arange(RUNS),len(PANELS))
    offer = (panels==PANELS.index('transfer')).astype(int)
    n = len(local)
    col = np.arange(n)
    state = np.full((4,n,2),.5)
    # Direct policy tracks net excess reward over a history-only prediction.
    state[2] = .02
    rows = np.arange(4)[:,None]
    dim = (STEPS,len(METHODS),n)
    route = np.empty(dim,np.int8)
    action = np.empty(dim,np.int8)
    trust = np.empty((STEPS,n,2),np.float32)
    for t in range(STEPS):
        h = data['h'][t,local]
        coin = data['tie'][t,local]
        trust[t] = state[0]
        a,b = state[:,:,0],state[:,:,1]
        ports = np.zeros((len(METHODS),n),np.int64)
        ports[:4] = np.where(a==b,coin,b>a)
        # Conditional one-step intervention exchanges historical support only.
        ports[7] = np.where(a[0]==b[0],coin,a[0]>b[0])
        levels = np.full_like(ports,LEVELS)
        levels[:4] = np.rint(LEVELS*np.maximum(a,b)).astype(int)
        levels[2] = LEVELS
        levels[6] = LEVELS//2
        levels[7] = levels[0]
        eligible = gain[family,offer,LEVELS,h]>0
        buy = gain[family,offer,levels,h]>0
        buy[2] = eligible[2] & (np.maximum(a[2],b[2])>0)
        buy[5] = False
        # Exploratory checks cost exactly as much as any other. They are
        # allowed only on trials where a reliable packet is predicted useful.
        randomize = (data['explore'][t,local]<EXPLORE)&eligible
        randomize[3:7] = False
        ports = np.where(randomize,data['random_port'][t,local],ports)
        buy |= randomize
        if randomize.any():
            levels[:2] = np.rint(LEVELS*state[:2][rows[:2],col,ports[:2]]).astype(int)
            levels[7] = np.rint(LEVELS*state[0,col,1-ports[7]]).astype(int)
        # Skip decisions get a constant placeholder, never an unpurchased response.
        k = np.where(buy,data['packet'][t,col,ports],0)
        take = np.where(buy,choose[family,offer,levels,h,k],skip[family,offer,h])
        route[t] = buy*(ports+1)
        action[t] = take
        y = data['pay'][t,local,take[:4]]
        q0 = pre[family[:4],h,take[:4]]
        q1 = post[family[:4],h,k[:4],take[:4]]
        prob0 = np.where(y==1,q0,1-q0)
        prob1 = np.where(y==1,q1,1-q1)
        # An accepted safe offer has no binary feedback.
        w = state[rows,col,ports[:4]]
        likelihood = w*prob1+(1-w)*prob0
        new = np.where(buy[:4]&(take[:4]!=3),w*prob1/np.maximum(likelihood,1.e-15),w)
        excess = y[2]-FEES[take[2]]-COST-best[0,offer,h]
        new[2] = np.where(buy[2],w[2]+DIRECT_RATE*(excess-w[2]),w[2])
        state[rows,col,ports[:4]] = new
        state *= 1-2*HAZARD
        state += HAZARD
        state[2] += 2*HAZARD*(.02-.5)
    assert np.isfinite(state).all() and trust.min()>=0 and trust.max()<=1
    assert np.array_equal(route[:,0]>0,route[:,7]>0)
    assert not (action[:,:,offer==0]==3).any()
    # Reconstruct passive choices from just the active transcript. Replay at
    # full precision using sequential posterior updates, with no world labels.
    support = np.full((n,2),.5)
    for t in range(STEPS):
        h = data['h'][t,local]
        used = route[t,0]
        j = np.maximum(used-1,0)
        response = np.where(used>0,data['packet'][t,col,j],0)
        w = support[col,j]
        level = np.rint(LEVELS*w).astype(int)
        decided = np.where(used==0,skip[0,offer,h],choose[0,offer,level,h,response])
        assert np.array_equal(decided,action[t,0])
        assert np.array_equal(support.astype(np.float32),trust[t])
        y = data['pay'][t,local,decided]
        blind = np.abs(1-y-pre[0,h,decided])
        informed = np.abs(1-y-post[0,h,response,decided])
        # For binary y, abs(1-y-p) is its likelihood. Use the identical order
        # of operations to avoid changing downstream decisions near a grid edge.
        blind = np.where(y==1,pre[0,h,decided],blind)
        informed = np.where(y==1,post[0,h,response,decided],informed)
        denom = w*informed+(1-w)*blind
        support[col,j] = np.where((used>0)&(decided!=3),w*informed/np.maximum(denom,1.e-15),w)
        support = support*(1-2*HAZARD)+HAZARD
    assert np.array_equal(support,state[0])
    return route,action,trust,state
