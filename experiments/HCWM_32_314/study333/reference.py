"""Finite likelihood audit. This analyst knows the design distribution but sees no realized flags."""
from itertools import product
import numpy as np
import pandas as pd
from .world import BLOCKS,COSTS,ETA,PROBES,STATE,GOALS,observe,joint


def pr(a,b,p):
    return np.where(a==b,1-p,p)


def law(h,m,n):
    # P(history, optional response, current body | specified rates, chosen command)
    a = np.zeros((16,5,2))
    r1,r2,early,late = STATE.T
    for sensor,body,flip,anchor in product(range(2),repeat=4):
        w = .25*(h if flip else 1-h)*pr(sensor,anchor,n)
        w = w*pr(r1,anchor,m)*pr(r2,anchor,m)
        w = w*pr(early,sensor^body^flip,n)*pr(late,sensor^body,n)
        a[:,0,body] += w
        for u,y in product(range(2),repeat=2):
            a[:,1+2*u+y,body] += w*pr(y,sensor^(u*body),n)
    d = a.sum(2)
    np.testing.assert_allclose(d[:,0],d[:,1]+d[:,2],atol=1.e-14)
    np.testing.assert_allclose(d[:,0],d[:,3]+d[:,4],atol=1.e-14)
    np.testing.assert_allclose(d[:,0].sum(),1.)
    return a


def audit(out):
    # All 16 noiseless two-axis states must have distinct rest/pulse signatures.
    b,p = np.repeat(GOALS,4,axis=0),np.tile(GOALS,(4,1))
    rest = observe(b,p,0,0)
    move = observe(b,p,2,0)
    assert len(np.unique(move,axis=0))==4
    assert len(np.unique(np.column_stack([rest,move]),axis=0))==16
    assert np.array_equal(move^rest,b)
    L = np.stack([law(*rates) for rates in BLOCKS])
    # Check separation of each pair of nuisance laws with a fixed probe.
    rows = []
    def keys(a):
        return [[0,0]] if a==0 else [[1+2*i+x,1+2*j+y] for x,y in GOALS for i,j in [PROBES[a]]]
    for action in range(5):
        dist = []
        for i,j in keys(action):
            dist.append(np.einsum('ri,rj->rij',L[:,:,i].sum(-1),L[:,:,j].sum(-1)))
        dist = np.stack(dist,axis=-1).reshape(8,-1)
        np.testing.assert_allclose(dist.sum(1),1.)
        for i in range(8):
            for j in range(i):
                rows.append([action,j,i,.5*abs(dist[i]-dist[j]).sum()])
    df = pd.DataFrame(rows,columns=['probe','block_a','block_b','total_variation'])
    df.to_csv(out/'separation.csv',index=False)
    assert df.groupby(['block_a','block_b']).total_variation.max().min()>1.e-6

    # Joint posterior integrates out the unannounced common rate block.
    table = np.zeros((256,5,5,2))
    gross = np.zeros((256,5))
    history = None
    for a in range(5):
        mass = np.zeros(256)
        for i,j in keys(a):
            joint_law = np.einsum('rik,rjl->ijkl',L[:,:,i],L[:,:,j]).reshape(256,2,2)/8
            z = joint_law.sum((1,2))
            assert (z>0).all()
            mass += z
            posterior = np.stack([joint_law[:,1,:].sum(1),joint_law[:,:,1].sum(1)],axis=1)/z[:,None]
            payouts = ETA+(1-2*ETA)*posterior
            table[:,i,j] = payouts
            gross[:,a] += z*np.maximum(payouts,1-payouts).mean(1)
        if history is None:
            history = mass
        np.testing.assert_allclose(mass,history,atol=1.e-14)
    assert np.isclose(history.sum(),1.)
    gross /= history[:,None]
    values = []
    for cost in COSTS:
        net = gross-cost*(np.arange(5)>0)
        adaptive = history@net.max(1)
        fixed = (history@net).max()
        values.append([cost,16,4,history@gross[:,0],fixed,adaptive,adaptive-fixed,
                       history@(net.argmax(1)>0)])
    frame = pd.DataFrame(values,columns=['cost','both_unique','motion_only_unique','skip',
                                         'best_fixed','adaptive','gain','probe_rate'])
    frame.to_csv(out/'feasibility.csv',index=False)
    # Stop before training if no policy can profitably condition probe choice on its history.
    assert frame.gain.min()>1.e-6
    np.savez(out/'reference.npz',likelihood=L,table=table,gross=gross,history=history)


class Reference:
    def __init__(self,out):
        with np.load(out/'reference.npz') as f:
            self.gross,self.table = f['gross'],f['table']

    def choose(self,codes,cost):
        return (self.gross[joint(codes)]-cost*(np.arange(5)>0)).argmax(1)

    def decide(self,codes,goals,key):
        p = self.table[joint(codes),key[:,0],key[:,1]]
        return (p>.5).astype(int)^goals,np.maximum(p,1-p)
