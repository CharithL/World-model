"""Three forecasts of what a chosen test will return and how the action will pay."""
import numpy as np
from study337.world import grids,index,H,P
from study338.policy import archive,roll as locked_roll,EXPLORE,HAZARD,LEVELS
from .design import hypotheses,COST,FEE,RUNS,STEPS,SLOTS,N

# Preserve half the prior for a useful test, splitting the other half equally.
PRIOR = np.array([.5,.25,.25])
ACTIVE = ('three','token_only','packet_only','count_three')
OLD = ('two','count_two','direct','no_random','frozen','never')
METHODS = ACTIVE+('exchange',)+OLD


def table(model,tally):
    pre,p,r = hypotheses(model)
    ix = index(grids(H),H,tally)
    k = index(grids(P),P,tally)
    base = (pre-FEE).max(1)
    joint = p[:,:,:,None]*(r-FEE)
    skip = (pre-FEE).argmax(1)[ix]
    levels = LEVELS+1
    # Build the decision table in slices. Grid coordinates are live and repeat.
    gains = np.full((levels,levels,len(ix)),-np.inf)
    policy = np.zeros((levels,levels,len(ix),len(k)),np.int8)
    for i in range(levels):
        x = i/LEVELS
        z = np.arange(levels-i)[:,None,None,None]/LEVELS
        mass = x*joint[:,0]+z*joint[:,2]+np.maximum(1-x-z,0)*joint[:,1]
        gain = mass.max(-1).sum(-1)-COST-base
        gains[i,:levels-i] = gain[:,ix]
        policy[i,:levels-i] = mass.argmax(-1)[:,ix][:,:,k]
    # Expand only after integrating over the corresponding raw or count outcomes.
    return (gains,policy,skip,p[ix][:,:,k].transpose(0,2,1),
            r[ix][:,:,k,:].transpose(0,2,3,1))


def coordinates(w):
    x = np.rint(w[...,0]*LEVELS).astype(int)
    z = np.minimum(LEVELS-x,np.rint(w[...,2]*LEVELS).astype(int))
    return x,z


def evaluate_policies(d,seed):
    # No access to hidden schedule or availability within the control loop.
    old_r,old_a,_,old_state = locked_roll(d,seed)
    keep = np.concatenate([np.arange(j*RUNS,(j+1)*RUNS) for j in SLOTS])
    old_r = old_r[:,:len(OLD),keep]
    old_a = old_a[:,:len(OLD),keep]
    learned,count,_ = archive(seed)
    gain,policy,skip,p,r = [np.stack(x) for x in zip(table(learned,False),table(count,True))]
    family = np.array([0,0,0,1,0])[:,None]
    kind = family[:4]
    col = np.arange(N)
    rows = np.arange(4)[:,None]
    rep = col%RUNS
    inputs = d['packet'][:,keep]
    state = np.broadcast_to(PRIOR,(4,N,2,3)).copy()
    history = np.empty((STEPS,N,2,3),np.float32)
    route = np.empty((STEPS,5,N),np.int8)
    action = np.empty_like(route)
    passive = state[0].copy()
    for t in range(STEPS):
        h = d['h'][t,rep]
        history[t] = state[0]
        # Reassign only the two inactive explanations. Retain live probability,
        # each original history, current observations and exploration randomness.
        w = np.concatenate([state,state[:1][:,:,:,[0,2,1]]],axis=0)
        x,z = coordinates(w)
        qa = gain[family,x[:,:,0],z[:,:,0],h]
        qb = gain[family,x[:,:,1],z[:,:,1],h]
        port = np.where(qa==qb,d['tie'][t,rep],qb>qa)
        random = (d['explore'][t,rep]<EXPLORE)&(gain[family,LEVELS,0,h]>0)
        port = np.where(random,d['random_port'][t,rep],port)
        buy = (np.maximum(qa,qb)>0)|random
        k = np.where(buy,inputs[t,col,port],0)
        j = np.arange(5)[:,None]
        repair = policy[family,x[j,col,port],z[j,col,port],h,k]
        a = np.where(buy,repair,skip[family,h])
        route[t] = buy*(port+1)
        action[t] = a
        # Only the selected packet and chosen action's binary feedback are used.
        y = d['pay'][t,rep,a[:4]]
        likelihood = r[kind,h,k[:4],a[:4]]
        token = np.where(y[:,:,None]==1,likelihood,1-likelihood)
        packet = p[kind,h,k[:4]]
        evidence = packet*token
        evidence[1] = token[1]
        evidence[2] = packet[2]
        chosen = state[rows,col,port[:4]]
        posterior = chosen*evidence
        posterior /= posterior.sum(2,keepdims=True)
        state[rows,col,port[:4]] = np.where(buy[:4,:,None],posterior,chosen)
        state *= 1-2*HAZARD
        state += 2*HAZARD*PRIOR
        # Same readout on a passive copy of the active transcript, without choices
        # over acquisition. Neither unbought responses nor alternative tokens enter.
        used = route[t,0]
        jj = np.maximum(used-1,0)
        prev = passive[col,jj]
        i1,i2 = coordinates(prev)
        response = np.where(used>0,inputs[t,col,jj],0)
        replay = np.where(used>0,policy[0,i1,i2,h,response],skip[0,h])
        assert np.array_equal(replay,a[0])
        q = r[0,h,response,replay]
        update = prev*(p[0,h,response]*np.where(y[0,:,None]==1,q,1-q))
        update /= update.sum(1,keepdims=True)
        passive[col,jj] = np.where(used[:,None]>0,update,prev)
        passive *= 1-2*HAZARD
        passive += 2*HAZARD*PRIOR
    np.testing.assert_array_equal(passive,state[0])
    np.testing.assert_allclose(state.sum(-1),1.)
    routes = np.concatenate([route,old_r],axis=1)
    actions = np.concatenate([action,old_a],axis=1)
    # Before B can help, cells sharing a failure type must behave identically.
    paired = d['period']==1
    before = np.cumsum(paired,axis=0)==0
    for x,y in ((0,2),(1,3)):
        for v in (routes,actions):
            left = v[:,:,x*RUNS:(x+1)*RUNS].transpose(0,2,1)
            right = v[:,:,y*RUNS:(y+1)*RUNS].transpose(0,2,1)
            assert np.array_equal(left[before],right[before])
    return routes,actions,history,state,old_state[:,keep]
