"""Counterfactual hidden-state matching for the frozen 3.14 policies."""
from audit import loadnets
from collision import *
def controller(seed,after):
    raw=np.fromfile(f'base/contrast/main/{seed}.bin',dtype='f').astype(float)
    w=raw[:1024].reshape(32,32);inp=raw[1024:2048].reshape(32,32)
    bias=raw[2048:2080];heads=raw[2080:-4].reshape(4,32);off=raw[-4:]
    alpha=np.ones(32);alpha[24:]=.1
    # Both unmasked steps use the same dynamics regardless of the previous fault site.
    def step(h,tok):
        r=np.tanh(h@w+bias+inp[tok]);return alpha*r+(1-alpha)*h,alpha*(1-r*r)
    def forward(h,jac=False):
        u,du=step(h,6);v,dv=step(u,7)
        s=np.column_stack([u@heads[0]+off[0],v@heads[2:].T+off[2:]])
        if not jac:return s
        def back(g,d):return (g*d)@w.T+(1-alpha)*g
        return s,np.stack([back(heads[0],du),back(back(heads[2],dv),du),back(back(heads[3],dv),du)],1)
    return forward
def run(seed):
    X,b,t=data(seed,'matchdata');z=X[E].copy();t=t[E]
    stats=Stats(t)
    h=z[:,:32].astype(float);alt=.4*h+.6*z[:,67:99];mask=z[:,32:64]
    f=controller(seed,None);target=f(h)
    for _ in range(10):
        s,G=f(alt,True);res=target-s
        # Minimum-norm step with a small diagonal stabilizer.
        v=np.linalg.solve(G@G.transpose(0,2,1)+1e-10*np.eye(3),res[:,:,None])
        alt=np.clip(alt+(v.transpose(0,2,1)@G)[:,0],-1,1)
    alt=alt.astype('f').astype(float)
    diff=abs(f(alt)-target).max(1);dist=np.linalg.norm(h-alt,axis=1)
    keep=(diff<1e-5)&(dist>1e-7)&(abs(alt).max(1)<=1.00001)
    z[:,67:99]=alt;z[:,99:102]=z[:,64:67]
    def events(x):
        s=f(x*(1-2*mask));return np.column_stack([s[:,0]>0,s[:,1:].min(1)<=0]).astype('f')
    e0=events(h);e1=events(alt)
    reference=(e0==b[E,0]).all(1)
    stats.add('reference_agreement',reference)
    # Only score decisions replicated under both numeric implementations.
    keep&=reference
    stats.count('retained',keep);stats.add('distance',dist,keep)
    for k in [1,2]:stats.r[k]['max_residual']=float(diff[(t==k)&keep].max())
    change=e0!=e1
    picks=[keep&change[:,i]&~change[:,1-i] for i in [0,1]]
    ctrl=schedule(seed+5190000,len(z))[0]
    for m in ['delayed','pref','direct']:
        enc,head=loadnets(f'weights/{seed}_invert_{m}.npz')
        for j,name in enumerate(['A','C']):
            pick=picks[j];stats.count(name+'_n',pick)
            hits=[];both=[]
            for flip in [0,1]:
                w=z[pick].copy()
                if flip:w[:,:32],w[:,67:99]=w[:,67:99].copy(),w[:,:32].copy()
                if m=='pref':w[:,:32]=0;w[:,67:99]=0
                goals=np.ones(len(w)) if j==0 else e0[pick,0]
                q=query(goals,.25 if j==0 else .75,.375 if j==0 else .625)
                qs=[]
                for route in [0,1]:
                    r=np.c_[w,ctrl(route)[pick]]
                    if m=='direct':score=head.f(enc.f(np.c_[r,q],True))[:,0]
                    else:score=head.f(np.c_[enc.f(r,True),q])[:,0]
                    y=pm([e0,e1][flip^route][pick,j])*(1-2*j)
                    qs.append(.5+.5*np.sign(score)*y)
                hits.append(np.mean(qs,axis=0));both.append(qs[0]*qs[1])
            for k in [1,2]:
                sel=t[pick]==k
                assert sel.any()
                stats.r[k][m+'_'+name]=float(np.mean(np.array(hits)[:,sel]))
                stats.r[k][m+'_'+name+'_both']=float(np.mean(np.array(both)[:,sel]))
    for r in stats.r.values():
        for j in ['A','C']:
            assert r['pref_'+j]==.5
            r[j+'_adv_direct']=r['delayed_'+j]-r['direct_'+j]
    dump(f'results/matched_{seed}.json',stats.r)
if __name__=='__main__':run(int(sys.argv[1]))
