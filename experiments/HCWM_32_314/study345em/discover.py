"""Query-conditioned pair discovery. Imports E-L's unchanged RNN and reader."""
from pathlib import Path
import sys
import hashlib
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor
import base64
import zlib
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'study345el'))
import study as old

PAIRS=np.array(list(combinations(range(8),2)))
SEEDS=range(600,616)


def rng(seed,role):
    return np.random.default_rng([34513,seed,role])


def trial(g,ids,n):
    a=old.BANK[g.choice(ids,n)]
    e=old.BANK[g.integers(256,size=n)]
    w,m,pick=g.integers(4,size=(3,n))
    return a,e,w,m,pick


def channels(a,e,perm):
    return np.column_stack((a,e))[:,perm]


def sample(g,ids,n,perm):
    a,e,w,m,pick=trial(g,ids,n)
    return channels(a,e,perm),m,pick,(pick==old.reader(a,m)).astype(float)


def neural(seed,ids,perm):
    p=old.initial(rng(seed,3));g=rng(seed,1)
    mt={k:np.zeros_like(v) for k,v in p.items()}
    vt={k:np.zeros_like(v) for k,v in p.items()}
    history=[];observations=[]
    for i in range(1,1501):
        a,e,w,m,pick=trial(g,ids,128)
        xx=channels(a,e,perm)
        observations.append(np.column_stack((xx,m,pick,(pick==old.reader(a,m)).astype(int))))
        _,z,y=old.batch(a,e,w,m)
        loss,grad=old.lossgrad(p,old.EYE[xx].reshape(128,32),z,y)
        if i==1 or i%100==0:history.append(dict(seed=seed,step=i,loss=loss))
        for k in p:
            mt[k]=.9*mt[k]+.1*grad[k]
            vt[k]=.999*vt[k]+.001*grad[k]**2
            rate=.006 if i<=1200 else .0015
            p[k]-=rate*(mt[k]/(1-.9**i))/(np.sqrt(vt[k]/(1-.999**i))+1e-8)
    obs=np.concatenate(observations)
    assert all(np.isfinite(v).all() for v in p.values())
    return p,history,(obs[:,:8],obs[:,8],obs[:,9],obs[:,10].astype(float))


def fit(fitset,valset):
    x,m,pick,reward=fitset
    u,q,choice,y=valset
    counts=[];wins=[];scores=[]
    for j,k in PAIRS:
        key=((m*4+x[:,j])*4+x[:,k])*4+pick
        n=np.bincount(key,minlength=256)
        win=np.bincount(key,weights=reward,minlength=256)
        ref=((q*4+u[:,j])*4+u[:,k])*4+choice
        err=((1+win[ref])/(2+n[ref])-y)**2
        scores.append(np.bincount(q,weights=err,minlength=4)/np.bincount(q,minlength=4))
        counts.append(n);wins.append(win.astype(int))
    scores=np.array(scores)
    counts=np.array(counts).reshape(28,4,4,4,4)
    wins=np.array(wins).reshape(counts.shape)
    return scores.argmin(0),scores,counts,wins


def truth_pairs(perm,offset):
    inv=np.argsort(perm)
    return np.array([np.flatnonzero(np.all(PAIRS==np.sort(inv[[offset+m//2,offset+2+m%2]]),axis=1))[0]
                     for m in range(4)])


def predict(x,m,index,table):
    a=index[m];j,k=PAIRS[a].T
    i=np.arange(len(x))
    return table[a,m,x[i,j],x[i,k]].argmax(1)


def packed(name,a):
    return dict(name=name,shape=' '.join(map(str,a.shape)),dtype=a.dtype.str,
                base64_zlib=base64.b64encode(zlib.compress(a.tobytes(),9)).decode('ascii'))


def run(seed):
    g=rng(seed,0);perm=g.permutation(8);order=g.permutation(256)
    p,trace,train=neural(seed,order[:160],perm)
    val=sample(rng(seed,2),order[160:192],32768,perm)
    index,scores,n,wins=fit(train,val)
    gs=rng(seed,4)
    shuffled,ss,ns,ws=fit((*train[:3],gs.permutation(train[3])),(*val[:3],gs.permutation(val[3])))
    assert np.array_equal(ns,n)
    table=(wins+1)/(n+2)
    rand=rng(seed,5).integers(28,size=4)
    actual=truth_pairs(perm,0);wrong=truth_pairs(perm,4)
    b,w,m,j=np.indices((64,4,4,8)).reshape(4,-1)
    a=old.BANK[order[192:][b]]
    e=old.BANK[rng(seed,6).integers(256,size=(64,8))[b,j]]
    x=channels(a,e,perm);y=old.reader(a,m)
    guess=predict(x,m,index,table)
    def acc(pr):return float((pr==y).mean())
    acc0=acc(guess)
    _,z,_=old.batch(a,e,w,m)
    h=old.encode(p,old.EYE[x].reshape(len(x),32))
    logits=old.final(p,h,z)@p['O']+p['c']
    r=logits[:,4:].argmax(1)
    a2=a.copy();a2[:,:2]^=1
    e2=e.copy();e2[:,:2]^=1
    donor=predict(channels(a2,e,perm),m,index,table)
    other=predict(channels(a,e2,perm),m,index,table)
    edit=predict(x,m^1,index,table)
    should=old.reader(a,w)!=y
    repair=predict(x,w,index,table)!=guess
    regret=np.where(should&~repair,.75,np.where(~should&repair,.25,0.))
    sorted_scores=np.sort(scores,axis=0)
    d=dict(seed=seed,recovery=(index==actual).mean(),
           gap=(sorted_scores[1]-sorted_scores[0]).min(),held=acc0,
           never=(guess[m!=w]==y[m!=w]).mean(),true_pair=acc(predict(x,m,actual,table)),
           random=acc(predict(x,m,rand,table)),wrong=acc(predict(x,m,wrong,table)),
           shuffled=acc(predict(x,m,shuffled,(ws+1)/(ns+2))),
           memory_edit=(edit==old.reader(a,m^1)).mean(),
           donor=(donor==old.reader(a2,m)).mean(),external=(other==guess).mean(),
           repair=(repair==should).mean(),regret=regret.mean(),rnn=acc(r),
           rnn_world=(logits[:,:4].argmax(1)==w).mean(),reversal=(guess==old.reader(e,m)).mean())
    decision=[d['recovery']==1,d['gap']>=.05,acc0>=.99,d['never']>=.99,
              d['true_pair']-acc0<=.01,acc0-d['random']>=.40,acc0-d['wrong']>=.40,
              d['shuffled']<=.40,min(d['memory_edit'],d['donor'])>=.99,
              d['external']>=.99,d['repair']>=.99 and d['regret']<=.01,
              acc0-d['rnn']>=.05,acc0-d['reversal']>=.40,d['true_pair']>=.99]
    params={**p,'counts':n,'wins':wins,'shuffled_wins':ws,'perm':perm,'order':order,
            'selected':index,'true':actual,'wrong':wrong,'random':rand,'shuffle':shuffled,
            'brier':scores,'shuffle_brier':ss}
    rows=[dict(seed=seed,token=q,selected=int(index[q]),target=int(actual[q]),
               shuffled=int(shuffled[q]),best=sorted_scores[0,q],runner_up=sorted_scores[1,q])
          for q in range(4)]
    return d,trace,decision,[packed(k,v) for k,v in params.items()],rows


def main(out,workers):
    out.mkdir(parents=True,exist_ok=False)
    old.gradient_check();print('gradient check passed')
    rows=[];loss=[];checks=[];choices=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for s,(d,trace,test,pars,choice) in zip(SEEDS,pool.map(run,SEEDS)):
            rows.append(d);loss.extend(trace);checks.append(test);choices.extend(choice)
            print('seed',s,'recovery',d['recovery'],'held',d['held'],'rnn',d['rnn'])
            old.save(out/f'params{s}.csv',pars)
            old.save(out/'scores.csv',rows);old.save(out/'loss.csv',loss);old.save(out/'pairs.csv',choices)
    labels='recovery gap held never true_gap random_gain wrong_gain shuffled edits external repair rnn_gain reversal true_accuracy'.split()
    decisions=[]
    for i,key in enumerate(labels):
        count=int(np.array(checks)[:,i].sum())
        need=16 if i==13 else 12
        decision='PASS' if count>=need else 'FAIL'
        print(i+1,key,count,decision)
        decisions.append(dict(id=i+1,criterion=key,passed=count,required=need,decision=decision))
    old.save(out/'checks.csv',decisions)
    old.save(out/'summary.csv',[dict(metric=k,mean=np.mean([r[k] for r in rows]),
             minimum=min(r[k] for r in rows),maximum=max(r[k] for r in rows)) for k in rows[0] if k!='seed'])
    with (out/'manifest.sha256').open('w') as f:
        for path in sorted(out.glob('*.csv')):
            print(hashlib.sha256(path.read_bytes()).hexdigest(),' '+path.name,file=f)
    print('manifest',hashlib.sha256((out/'manifest.sha256').read_bytes()).hexdigest())


if __name__=='__main__':main(Path(sys.argv[1]),int(sys.argv[2]))
