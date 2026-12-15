"""HCWM 3.17. No training or scoring on the 3.16 test sample."""
import sys
from scipy.optimize import linear_sum_assignment
from study317.common import np, read, cells, monitor, loadnets, output

def permute(rng):
    # Each sign intervention is constant within each group. Preserve slow/fast strata.
    p=np.arange(32)
    for slow in (False,True):
        for block in range(4):
            ids=np.flatnonzero(((np.arange(32)>=24)==slow)&((np.arange(32)%8//2)==block))
            p[ids]=np.roll(rng.permutation(ids),1)
    assert np.array_equal(np.sort(p),np.arange(32))
    return p

def recover(observed,reference):
    # Squared distances between the activation traces of every pair of units.
    a,b=observed.astype(float),reference.astype(float)
    cost=(a*a).sum(0)[:,None]+(b*b).sum(0)[None,:]-2*a.T@b
    src,dst=linear_sum_assignment(cost)
    return src[np.argsort(dst)]

def ridge(source,target):
    u,v=source.astype(float),target.astype(float)
    a,b=u.mean(0),v.mean(0);u-=a;v-=b
    w=np.linalg.solve(u.T@u+len(u)*.001*np.eye(32),u.T@v)
    return lambda h: ((h-a)@w+b).astype('f')

def replace(x,hidden):
    z=x.copy();z[:,:32]=hidden
    return z

def study(folder):
    for seed in range(31101,31125):
        pair=(seed-31101)//2;partner=seed+1 if seed%2 else seed-1
        x0,x=read(folder,seed);y0,y=read(folder,partner)
        rng=np.random.default_rng(3170000+seed)
        p=permute(rng)
        assert np.array_equal(x[:,32:64][:,p],x[:,32:64])
        inverse=np.argsort(p)
        learned=recover(x0[:,:32][:,p],x0[:,:32])
        xperm=replace(x,x[:,:32][:,p])
        restored=replace(xperm,xperm[:,:32][:,inverse])
        inferred=replace(xperm,xperm[:,:32][:,learned])
        assert np.array_equal(restored,x)
        # Unlabeled calibration on a different task. Transform only the partner channel.
        adapter=ridge(y0[:,:32],x0[:,:32])
        aligned=replace(y,adapter(y[:,:32]))
        muted=replace(y,np.zeros_like(y[:,:32]))
        cmd=(2*rng.integers(0,2,len(x))-1).astype('f')*2
        nets={m:loadnets(f'weights/{seed}_invert_{m}.npz') for m in ('delayed','direct','pref')}
        for task,event,ix,q,tar in cells(x,y):
            def test(m,h=x,b=y):return monitor(nets[m],m,h[ix],b[ix],cmd[ix],q,tar)
            r=dict(seed=seed,pair=pair+1,task=task,event=event,n=len(ix),recovered_fraction=np.mean(learned==inverse))
            for m in ('delayed','direct','pref'):
                baseline=test(m)
                displaced=test(m,xperm)
                if m=='pref':assert np.array_equal(displaced,baseline)
                if m=='delayed':
                    assert np.array_equal(test(m,restored),baseline)
                    r['inverse_loss']=0.
                    r['learned_loss']=float((baseline[:,0]-test(m,inferred)[:,0]).mean())
                    r['muted_foreign']=float(test(m,x,muted)[:,1].mean())
                for name,value in [('home',baseline[:,0]),('permuted',displaced[:,0]),
                                   ('foreign',baseline[:,1]),('both',baseline[:,2]),
                                   ('loss',baseline[:,0]-displaced[:,0])]:
                    r[m+'_'+name]=float(np.mean(value))
                if m!='pref':
                    fix=test(m,x,aligned)
                    r[m+'_aligned']=float(fix[:,1].mean())
                    r[m+'_align_gain']=float((fix[:,1]-baseline[:,1]).mean())
                    r[m+'_align_both']=float(fix[:,2].mean())
            r['align_minus_pref']=r['delayed_aligned']-r['pref_foreign']
            r['align_minus_direct']=r['delayed_aligned']-r['direct_aligned']
            yield r

if __name__=='__main__':
    output('study317',list(study(sys.argv[1])),dict(delayed_loss=.05,delayed_align_gain=.05,
           delayed_aligned=.70,delayed_align_both=.60,align_minus_pref=.05,align_minus_direct=.05))
