"""Run one independent replicate on all four sensor encodings."""
import sys
import hashlib
from pathlib import Path
import subprocess
import numpy as np
import pandas as pd
from network import fit,init,check
from data import WORLDS,read,encode,key
from evaluate import screen,losses,predict,live,simple,inspect_units


def run(index,exe,folder):
    assert 0<=index<32
    seed = 23000000+1000*index
    panel = 'first' if index<16 else 'confirm'
    check()
    # Each anonymous channel is useful twice per panel. Labels used only to score.
    j = np.random.default_rng(2307+index//16).permutation(np.tile(np.arange(8),2))[index%16]
    f=folder/f'{index}.bin'
    with f.open('wb') as out:
        subprocess.run([exe,str(seed)],check=True,stdout=out)
    scenes,u,b,cpp=read(f,seed)
    f.unlink()
    cache,save,metrics,choices,traces={},{},[],[],{}
    trace_rows=[]
    tests=['legacy','switch','matched','shuffled']
    info=dict(panel=panel,seed=index)
    def evaluate(obs,name,net,pick,live_test=True):
        ans={}
        for case in tests:
            ans[case]=predict(obs[case],net,name,pick)[0]
        ans['wipe']=predict(obs['switch'],net,name,pick,True)[0]
        if name!='supervised' and not name.startswith('swap'):
            z=obs['test']
            ans['loss']=losses(z,net,key(z,name,pick)).mean()
        if live_test:
            for scale,tag in [(1.,'life'),(.75,'weak')]:
                steps,healthy=live(obs['live'],u,b,scale,name,net,pick)
                ans[tag]=steps.mean()
                ans[tag+'_buy']=healthy
        return ans

    def train(z,arm,pick):
        n={'base':4,'core':16,'direct':4,'supervised':4,'candidate':64,'sham':64}[arm]
        k=key(z,arm,pick)
        digest=hashlib.sha256(k.tobytes()).hexdigest()
        cache_key=(digest,arm=='supervised')
        if cache_key not in cache:
            w,tr=fit(k,z.a,z.e,n,seed+103,z.s if arm=='supervised' else None)
            cache[cache_key]=w
            traces[arm]=[digest,hashlib.sha256(b''.join(x.tobytes() for x in w)).hexdigest(),
                         *tr.reshape(8,40).mean(axis=1)]
        else:
            w=cache[cache_key]
            traces[arm]=[digest,hashlib.sha256(b''.join(x.tobytes() for x in w)).hexdigest()]
        return w

    for world in WORLDS:
        obs=encode(scenes,seed+101,world,j)
        if world=='known':
            # Separate capacity references, both with raw delay access.
            for name in ['supervised','direct']:
                w=train(obs['fit'],name,None)
                result=evaluate(obs,name,w,None,name!='supervised')
                metrics.append(dict(**info,world='reference',arm=name,**result))
                for i,x in enumerate(w):
                    save[f'{name}_{i}']=x
            for name in ['map2','zero','short','high']:
                vals={case:simple(obs[case])[name] for case in tests}
                metrics.append(dict(**info,world='reference',arm=name,**vals))
            for col,name in enumerate(['bayes','cycle','accept']):
                vals={}
                for si,(scale,tag) in enumerate([(1.,'life'),(.75,'weak')]):
                    steps,buy=live(obs['live'],u,b,scale,name)
                    assert np.array_equal(steps,cpp[:,si,col]), (name,scale,np.sum(steps!=cpp[:,si,col]))
                    vals[tag]=steps.mean()
                    vals[tag+'_buy']=buy
                metrics.append(dict(**info,world='reference',arm=name,**vals))
        nets={n:train(obs['fit'],n,None) for n in ['base','core']}
        scores,marginal,count=screen(obs['screen'],nets['core'])
        pick=int(np.argmax(scores))
        flag=bool(scores[pick]>3.5)
        # Also fit the shadow candidate when the gate stays shut, for auditing.
        for arm in ['candidate','sham']:
            nets[arm]=train(obs['fit'],arm,pick)
        z=obs['select']
        selection={name:losses(z,w,key(z,name,pick)) for name,w in nets.items()}
        gain=selection['core']-selection['candidate']
        se=gain.std(ddof=1)/np.sqrt(len(gain))
        keep=bool(flag and gain.mean()>max(.001,3*se))
        chosen='candidate' if keep else 'core'
        target=j if world in ['missing','joint'] else -1
        choices.append(dict(**info,world=world,target=target,pick=pick,
                            marginal=marginal,counts=count,screen=int(flag),expand=int(keep),
                            deployed=chosen,gain=gain.mean(),se=se,
                            **{f't{i}':val for i,val in enumerate(scores)},
                            **{'val_'+name:x.mean() for name,x in selection.items()}))
        # Only the decision above authorizes deployment. The tests never route.
        for name,w in nets.items():
            row=evaluate(obs,name,w,pick)
            if name=='candidate':
                audit=inspect_units(obs['rank'],obs['switch'],w,init(64,seed+103),pick,
                                    np.random.default_rng(seed+104))
                row.update(audit)
            metrics.append(dict(**info,world=world,arm=name,**row))
            if name==chosen:
                metrics.append(dict(**info,world=world,arm='deployed',**row))
                for i,x in enumerate(w):
                    save[f'{world}_{i}']=x
        for mode in ['swap_x','swap_b']:
            row=evaluate(obs,mode,nets['candidate'],pick)
            metrics.append(dict(**info,world=world,arm=mode,**row))
        for arm,log in traces.items():
            rows=[*info.values(),world,arm,*log]
            trace_rows.append(rows)
        traces.clear()
        del obs
    pd.DataFrame(metrics).to_csv(folder/f'm{index}.csv',index=False)
    pd.DataFrame(choices).to_csv(folder/f'c{index}.csv',index=False)
    pd.DataFrame(trace_rows,columns=['panel','seed','world','arm','key_hash','weights_hash',
                                   *[f'loss_{40*i}' for i in range(1,9)]]).to_csv(
        folder/f't{index}.csv',index=False)
    save['index']=np.array([index,j])
    np.savez_compressed(folder/f'model{index:02d}.npz',**save)
    print(f'{panel} seed {index} completed, {len(cache)} distinct fits',flush=True)


if __name__=='__main__':
    run(int(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
