"""3.40A. Exact observations, planning bounds and forward integration of controllers."""
from pathlib import Path
import sys
import hashlib
import itertools
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from study339.design import BASELINE, MASS, COST, FEE, hypotheses
from study337.world import grids, index, H, P

T, LOOK, BUDGET = 3072, 512, .375
D, K, A = 13, 9, 3
NODES = (24, 48)
DURATIONS = (64, 256, 768)
TOL = 2.e-10


def check(x,y):
    np.testing.assert_allclose(x,y,rtol=0,atol=TOL)


def laws():
    # Reduce the raw pairs to sufficient mismatch counts. Integrate before dividing.
    before,p,y = hypotheses(BASELINE)
    h,k = [index(grids(n),n,True) for n in (H,P)]
    mass = np.bincount(h,weights=MASS)
    c = np.eye(D)[h].T * MASS[None,:] / mass[:,None]
    b = c@before
    prob = np.einsum('dh,hjl,lk->jdk',c,p,np.eye(K)[k])
    hit = np.einsum('dh,hjl,hjla,lk->jdka',c,p,y,np.eye(K)[k])
    law = np.stack([prob[...,None]-hit,hit],-1) # state,d,k,action,token
    assert law.min()>0
    check(law.sum((2,4)),np.ones((3,D,A)))
    check(hit.sum(2),np.broadcast_to(b,(3,D,A)))
    check(b[h],before)
    check((hit/prob[...,None])[:,h[:,None],k[None,:],:].transpose(1,0,2,3),y)
    check(prob[0],prob[1])
    start = (b-FEE).max(1)
    net = hit-prob[...,None]*(FEE+start[:,None,None]+COST)
    check((net[0].max(-1).sum(1).clip(min=0)@mass)+start@mass,.7632951827241806)
    return mass,start,law,net


def one_step(out):
    mass,start,L,R = laws()
    rows = []
    for x in np.linspace(0,1,101):
        q = np.array([x*R[0]+(1-x)*(u*R[2]+(1-u)*R[1])
                      for u in (0,.25,.5,.75,1)])
        raw = q.max(-1).sum(-1)
        optional = raw.clip(min=0)
        check(optional,np.broadcast_to(optional[:1],optional.shape))
        rows.append((x,100*(optional[0]@mass),100*np.ptp(optional,axis=0).max(),
                     100*np.ptp(raw,axis=0).max()))
    pd.DataFrame(rows,columns=['p_live','option_points','largest_option_range',
                               'largest_compulsory_range']).to_csv(out/'one_step.csv',index=False)
    assert R[1,2,0].argmax()!=0 and R[2,2,0].argmax()==0
    # Under each rule, the same action is applied to both hypotheses.
    rows = []
    for i,j in ((0,2),(0,1),(1,2),(2,1),(1,0),(2,0)):
        for tag,a in [('as_live',R[0].argmax(-1)),('protect_sensor',np.full((D,K),2)),
                      ('unprotected',np.zeros((D,K),int))]:
            M = L[:,np.arange(D)[:,None],np.arange(K)[None,:],a,:]
            b = M.sum(-1)
            pkt = mass@np.sum(b[i]*np.log(b[i]/b[j]),axis=1)
            total = mass@np.sum(M[i]*np.log(M[i]/M[j]),axis=(1,2))
            assert total>0 and total>=pkt-TOL
            rows.append((i,j,tag,pkt,total-pkt,total,np.log(20)/total))
    pd.DataFrame(rows,columns=['truth','alternative','policy','packet_kl','outcome_kl',
                 'joint_kl','expected_log20_equivalent']).to_csv(out/'evidence.csv',index=False)
    if abs(rows[3][3])>TOL or rows[4][4]<=0:
        raise AssertionError('sham control')


def world(duration,permanent=False):
    f = 1/duration
    r = 0. if permanent else f
    return np.array([[1-f,f/2,f/2],[r,1-r,0],[r,0,1-r]])


def grid(n,full):
    # Coordinates are (live, sham). Merged always splits its remaining mass equally.
    if not full:
        x = np.arange(n+1)/n
        return np.column_stack([x,(1-x)/2,(1-x)/2]),None
    a,b = np.tril_indices(n+1)
    i,j = a-b,b
    lookup = np.full((n+2,n+2),-1)
    lookup[i,j] = np.arange(i.size)
    return np.column_stack([i,j,n-i-j])/n,lookup.astype(np.int32)


def corners(post,n,lookup):
    # Probabilistic rounding is used in controllers. In the value recursion the
    # same weights interpolate the upper bound by convexity of finite-horizon value.
    x = np.clip(post[...,0]*n,0,n)
    i = x.astype(np.int32)
    f = x-i
    if lookup is None:
        return np.stack([i,np.minimum(i+1,n)],-1),np.stack([1-f,f],-1)
    y = np.minimum(np.clip(post[...,1]*n,0,n),n-x)
    j = y.astype(np.int32)
    g = y-j
    high = f+g>1
    w = np.stack([np.abs(1-f-g),np.where(high,1-g,f),np.where(high,1-f,g)],-1)
    ids = np.stack([lookup[i+high,j+high],lookup[i+1,j],lookup[i,j+1]],-1)
    assert w[ids<0].sum()<1.e-7 and w.min()>=0
    ids[ids<0] = 0
    return ids,w


def operator(b,n,lookup,F,L,R):
    # Flatten (belief, ordinary count, reading, action) into rows.
    size = len(b)
    prob = (b@L.reshape(3,-1)).reshape(size,D,K,A,2)
    after = (b[:,None,:]*L.reshape(3,-1).T)@F
    after /= prob.reshape(size,-1,1)
    cols,w = corners(after,n,lookup)
    depth = 2*w.shape[-1]
    w *= prob.reshape(size,-1,1)
    m = csr_matrix((w.ravel(),cols.ravel(),np.arange(size*D*K*A+1,dtype=np.int32)*depth),
                   shape=(size*D*K*A,size))
    m.eliminate_zeros()
    si,sw = corners(b@F,n,lookup)
    check((sw[:,:,None]*b[si]).sum(1)[:,0],(b@F)[:,0])
    if lookup is not None:
        check((sw[:,:,None]*b[si]).sum(1),b@F)
    immediate = (b@R.reshape(3,-1)).reshape(size,D,K,A)
    return m,si,sw,immediate,prob.sum(-1)


def plan(op,mass,extra):
    m,si,sw,immediate,pk = op
    rewards = immediate-extra*pk
    v = np.zeros(len(si))
    for t in range(LOOK):
        skip = (sw*v[si]).sum(1)
        q = (m@v).reshape(rewards.shape)+rewards
        buy = np.maximum(np.maximum(q[...,0],q[...,1]),q[...,2]).sum(-1)
        new = np.maximum(buy,skip[:,None])@mass
        delta = new-v
        v = new
    upper = v+(T-LOOK)*delta.max()
    return buy>skip[:,None],q.argmax(-1),upper,delta.min(),delta.max()


def execute(b,n,lookup,F,L,R,mass,buy,action,actual):
    # Propagate the joint distribution of true state and controller memory.
    # All choices precede the outcome. No simulated paths or truth labels enter the policy.
    size = len(b)
    ii,hh,kk = np.indices((size,D,K))
    selected = L[:,hh,kk,action,:].transpose(1,2,3,4,0)
    post = (selected*b[:,None,None,None,:])@F
    post /= post.sum(-1,keepdims=True)
    idx,w = corners(post,n,lookup)
    si,sw = corners(b@F,n,lookup)
    skipped = (~buy)@mass
    g = (R[:,hh,kk,action].sum(-1)*buy)@mass
    trans = []
    for state in range(3):
        event = selected[...,state]*buy[:,:,None,None]*mass[None,:,None,None]
        col = np.column_stack([si,idx.reshape(size,-1)])
        data = np.column_stack([sw*skipped[:,None],(w*event[...,None]).reshape(size,-1)])
        m = csr_matrix((data.ravel(),col.ravel(),np.arange(size+1)*col.shape[1]),shape=(size,size))
        m.eliminate_zeros()
        m.sum_duplicates()
        check(m@np.ones(size),np.ones(size))
        trans.append(m.T.tocsr())
    ans = []
    for name,truth in actual:
        p = np.zeros((3,size))
        p[0,b[:,0].argmax()] = 1.
        occ = np.zeros_like(p)
        for _ in range(T):
            occ += p
            p = truth.T@np.stack([m@z for m,z in zip(trans,p)])
        occ /= T
        check(occ.sum(),1.)
        earned = (occ*g).sum(1)
        used = occ@(1-skipped)
        ans.append(dict(scenario=name,extra_gain=earned.sum(),purchases=used.sum(),
                        live_fraction=occ[0].sum(),live_purchases=used[0],
                        sham_purchases=used[1],repeat_purchases=used[2],
                        live_gain=earned[0],sham_gain=earned[1],repeat_gain=earned[2]))
    return ans


def study(params):
    duration,level,full = params
    n = level if full else (level+1)*(level+2)//2-1
    b,lookup = grid(n,full)
    mass,start,L,R = laws()
    F = world(duration)
    op = operator(b,n,lookup,F,L,R)
    ans = []
    live = R[0].max(-1).sum(1).clip(min=0)@mass
    for extra in (0.,.025):
        buy,action,upper,lo,hi = plan(op,mass,extra)
        top = upper[b[:,0].argmax()]/T
        for row in execute(b,n,lookup,F,L,R,mass,buy,action,
                           [('recurrent',F),('permanent',world(duration,True))]):
            oracle = row['live_fraction']*live
            assert row['extra_gain']<=oracle+TOL
            valid = full and row['scenario']=='recurrent'
            if valid:
                assert row['extra_gain']-extra*row['purchases'] <= top+TOL
            row.update(duration=duration,level=level,states=len(b),filter='full' if full else 'merged',
                       penalty=extra,baseline=start@mass,oracle_gain=oracle,
                       upper_penalized=top if valid else np.nan,residual_min=lo,residual_max=hi)
            ans.append(row)
    return ans


def match(frame):
    # Choose among the two controllers and never buying, allowing random assignment
    # once at lifetime start. Equal expected count, all lifetimes retained.
    pts = [(0.,0.)]+list(zip(frame.purchases,frame.extra_gain))
    mass,_,_,R = laws()
    reward = np.take_along_axis(R,R[0].argmax(-1)[None,:,:,None],axis=-1)[...,0].sum(-1)@mass
    x = frame.iloc[0].live_fraction
    pts.append((1.,x*reward[0]+(1-x)*reward[1:].mean()))
    return max(y+(v-y)*(BUDGET-x)/(u-x) for (x,y),(u,v) in itertools.permutations(pts,2)
               if x<=BUDGET<=u and u>x)


def report(df,out):
    df.to_csv(out/'controllers.csv',index=False)
    rows = []
    for (d,n),part in df[df.scenario=='recurrent'].groupby(['duration','level']):
        full = part[part['filter']=='full']
        merged = part[part['filter']=='merged']
        oracle = part.oracle_gain.mean()
        full0,merge0 = [x.iloc[0].extra_gain for x in (full,merged)]
        fm,mm = map(match,[full,merged])
        for tag,a,b,cap in [('free',full0,merge0,full.iloc[0].upper_penalized),
                            ('matched',fm,mm,(full.upper_penalized+full.penalty*BUDGET).min())]:
            cap = min(oracle,cap)
            assert max(a,b)<=cap+TOL
            base = part.iloc[0].baseline
            rows.append(dict(duration=d,level=n,arm=tag,full=100*(a+base),merged=100*(b+base),
                         upper_full=100*(cap+base),oracle=100*(oracle+base),
                         gain=100*(a-b),upper_gain=100*(cap-b)))
    summary = pd.DataFrame(rows)
    summary.to_csv(out/'bounds.csv',index=False)
    primary = summary[(summary.duration==256)&(summary.arm=='free')]
    upper = primary.upper_full.min()-primary.merged.max()
    fine = primary.iloc[-1].gain
    verdict = 'SKIP_340B_BOUND' if upper<.5-1.e-7 else (
              'SKIP_340B_LOW_DEMONSTRATED_GAIN' if fine<.25 else 'RUN_340B')
    msg = f'{verdict}\nprimary upper {upper:.9f} points\nfine implemented difference {fine:.9f} points\n'
    (out/'decision.txt').write_text(msg)
    print(summary.to_string(index=False))
    print(msg)


if __name__=='__main__':
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=False)
    one_step(out)
    jobs = list(itertools.product(DURATIONS,NODES,[True,False]))
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(study,jobs))
    report(pd.DataFrame(sum(results,[])),out)
    with (out/'outputs.sha256').open('w') as f:
        for p in sorted(out.glob('*')):
            if p.name!='outputs.sha256':
                print(hashlib.sha256(p.read_bytes()).hexdigest(),p.name,sep='  ',file=f)
