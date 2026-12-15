"""Report all 24 monitor directions, but use 12 independent pairs for intervals."""
from pathlib import Path
import sys,zipfile
from study317.common import np,read,cells,monitor,loadnets,output
from study318.adapter import LocalMap,advantage,choose
N=32768

def evaluate(folder,pair):
    lo=31101+2*pair
    bodies=[read(folder,k,N)[1] for k in [lo,lo+1]]
    maps=[LocalMap(folder/f'{k}.npz') for k in [lo,lo+1]]
    # Compute test predictions without feeding either test event to the adapters.
    pred=[]
    for k,b in enumerate(bodies):
        args=(b[:,:32],b[:,32:64],b[:,64:67])
        corrected,plain=maps[k].forecast(*args)
        wrong=maps[1-k].forecast(*args)[0]
        pred.append(dict(fixed=corrected,plain=plain,wrong=wrong,unchanged=b[:,64:67]))
    rng=np.random.default_rng(3181000+pair)
    sw=rng.random((N//32,32))<.25;sw[:,0]=False
    active=((rng.integers(2,size=(N//32,1))+sw.cumsum(1))%2).ravel()
    sw=sw.ravel()
    command=2*(2*rng.integers(0,2,N)-1).astype('f')
    for home in (0,1):
        seed=lo+home;partner=1-home
        x,y=bodies[home],bodies[partner]
        nets={m:loadnets(f'weights/{seed}_invert_{m}.npz') for m in ('delayed','pref','direct')}
        for task,event,ix,q,target in cells(x,y):
            j=int(event=='check')
            g=np.ones(len(ix),'f') if j==0 else x[ix,68]
            price,outside=(.125,.4375) if not j else (.625,.6875)
            route=active[ix]^home
            moves=command[ix];s=sw[ix];cols=np.arange(len(ix))
            assert s.sum()>=30
            r=dict(seed=seed,pair=pair+1,task=task,event=event,n=len(ix),switched=int(s.sum()))
            def record(key,hits):
                r[key+'_home']=float(hits[:,0].mean())
                r[key+'_foreign']=float(hits[:,1].mean())
                r[key+'_both']=float(hits[:,2].mean())
                r[key+'_live']=float(hits[cols[s],route[s]].mean())
            for m in nets:
                hits=monitor(nets[m],m,x[ix],y[ix],moves,q,target)
                record(m,hits)
            for key in pred[home]:
                v=np.stack([advantage(pred[k][key][ix],g,price,outside) for k in (home,partner)])
                orders=[]
                for first in [0,1]:
                    arranged=v if first==0 else v[::-1]
                    score=np.stack([choose(arranged,moves,moves*(1 if k==first else -1)) for k in (0,1)])
                    acc=.5+.5*np.sign(score)*np.stack([target,-target])
                    orders.append(np.c_[acc.T,acc.prod(0)])
                assert np.array_equal(*orders)
                record(key,orders[0])
            # Simple selection alone. Keep each original monitor, duplicate its active channel.
            for tag,k,b,truth in [('home',home,x,target),('foreign',partner,y,-target)]:
                native=loadnets(f'weights/{lo+k}_invert_delayed.npz')
                z=monitor(native,'delayed',b[ix],b[ix],moves,q,truth)
                # Route 0 evaluates the nominated active copy, averaged over both channel orders.
                r['native_'+tag]=float(z[:,0].mean())
            for control in ('delayed','direct','pref','unchanged','wrong','native','plain'):
                r['gain_'+control]=r['fixed_foreign']-r[control+'_foreign']
            r['gain_live']=r['fixed_live']-r['delayed_live']
            alltask=x[:,67]==task
            scores=pred[partner]['fixed'][alltask]
            bit=scores[:,0]>0 if j==0 else scores[:,1:].min(1)<=0
            r['all_accuracy']=float((bit==y[alltask,68+j]).mean())
            yield r

def package(folder):
    # Deterministic archive of arrays. No temporary path or timestamp is stored.
    with zipfile.ZipFile('study318/maps.zip','w') as archive:
        for seed in range(31101,31125):
            name=f'{seed}.npz'
            archive.writestr(zipfile.ZipInfo(name), (folder/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
if __name__=='__main__':
    folder=Path(sys.argv[1])
    output('study318',[r for pair in range(12) for r in evaluate(folder,pair)],
           dict(fixed_foreign=.70,fixed_both=.60,fixed_live=.70,gain_delayed=.05,
                gain_direct=.05,gain_pref=.05,gain_unchanged=.05,gain_wrong=.05))
    package(folder)
