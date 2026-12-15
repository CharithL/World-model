import sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from study317.common import read,cells,monitor,loadnets,output
from study319.router import load_map,predicted_scores,decide

N=32768
ROOT=Path('study319')
def evaluate(folder,split,pair):
    lo=31101+pair*2
    bodies=[read(folder/split,k)[1] for k in (lo,lo+1)]
    rng=np.random.default_rng((8310000 if split=='original' else 9310000)+pair)
    switch=rng.random((N//32,32))<.25;switch[:,0]=False
    active=((rng.integers(2,size=(N//32,1))+switch.cumsum(1))%2).ravel()
    sw=switch.ravel()
    command=(2*rng.integers(2,size=N)-1).astype('f')*2
    maps=[load_map(ROOT/'maps.zip',seed) for seed in (lo,lo+1)]
    larger=[load_map('study318/maps.zip',seed) for seed in (lo,lo+1)]
    predictions={}
    for variant,adapter in [('small',maps),('large',larger),('wrong',maps[::-1])]:
        predictions[variant]=[predicted_scores(m,b[:,:32],b[:,32:64]) for m,b in zip(adapter,bodies)]
    for home in (0,1):
        seed=lo+home;other=1-home
        x,y=bodies[home],bodies[other]
        nets={m:loadnets(f'weights/{seed}_invert_{m}.npz') for m in ('delayed','pref','direct')}
        for task,event,ix,q,truth in cells(x,y):
            command0=command[ix]
            switched=sw[ix]
            route=active[ix]^home
            assert switched.sum()>=30
            row=dict(seed=seed,pair=pair+1,task=task,event=event,n=len(ix),switched=int(switched.sum()))
            def record(tag,hits):
                row[tag+'_foreign']=float(hits[:,1].mean())
                row[tag+'_both']=float(hits[:,2].mean())
                row[tag+'_live']=float(hits[np.arange(len(ix))[switched],route[switched]].mean())
            for tag in nets:record(tag,monitor(nets[tag],tag,x[ix],y[ix],command0,q,truth))
            g=np.ones(len(ix),'f') if event=='answer' else x[ix,68]
            fee,out=(.125,.4375) if event=='answer' else (.625,.6875)
            for tag,preds in predictions.items():
                scores=[preds[k][ix] for k in (home,other)]
                vals=[]
                for k in [0,1]:
                    observed=command0*(1-2*k)
                    sign=np.sign(decide(scores,command0,observed,g,fee,out))
                    assert np.array_equal(sign,np.sign(decide(scores[::-1],-command0,observed,g,fee,out)))
                    vals.append(.5+.5*sign*truth*(1-2*k))
                record(tag,np.c_[vals[0],vals[1],vals[0]*vals[1]])
            for ref in ['delayed','direct','pref','wrong','large']:
                row['over_'+ref]=row['small_foreign']-row[ref+'_foreign']
            yield row

if __name__=='__main__':
    folder=Path(sys.argv[1])
    with zipfile.ZipFile(ROOT/'maps.zip','w') as archive:
        for seed in range(31101,31125):
            name=f'{seed}.npz'
            archive.writestr(zipfile.ZipInfo(name),(folder/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    for split in ['original','fresh']:
        rows=[r for pair in range(12) for r in evaluate(folder,split,pair)]
        if split=='original':
            key=['seed','task','event']
            ref=pd.read_csv('study316/seeds.csv').set_index(key).sort_index()
            now=pd.DataFrame(rows).set_index(key).sort_index()
            assert now.index.equals(ref.index)
            for col in ['n','switched']:np.testing.assert_array_equal(now[col],ref[col])
            for model in ['delayed','direct','pref']:
                for metric in ['foreign','both','live']:
                    col=model+'_'+metric
                    np.testing.assert_allclose(now[col],ref[col],atol=2e-6,rtol=0)
        (ROOT/split).mkdir(exist_ok=True)
        print(split)
        output(ROOT/split,rows,dict(small_foreign=.70,small_live=.70,small_both=.60,
               over_delayed=.05,over_direct=.05,over_pref=.05,over_wrong=.05))
