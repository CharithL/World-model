"""Paired adaptation trials. No change flag, frozen prototypes and motor map."""
from simulate import *
def run(seed):
    r=np.random.default_rng(seed);n=512
    code=np.array([[r.permutation([0.,0.,0.,1.,1.,1.])] for _ in range(2)])
    code=np.concatenate([code,1-code],1)
    steps=r.permutation(D)
    values={}
    for phase in ['initial','stable','swap']:
        if phase=='initial': rng=r
        else: rng=np.random.default_rng(100000+seed)
        x,y,_=sample(rng,n,code,phase=='swap')
        act=rng.integers(4,size=n);delta=steps[act]
        obs=views(x,[0,0]).copy();obs+=rng.normal(0,.22,obs.shape)
        rew=read(views(y,[0,0]),delta)
        if phase=='initial':
            post=np.empty_like(obs)
            for a in range(4):post[act==a]=views(x[act==a],steps[a])
            post+=rng.normal(0,.22,post.shape)
            learned=movement(obs,post,act)
            _,w=prototypes(rng,obs)
        trace=read(encode(obs,w),learned[act])
        values[phase]=(trace,rew)
    for phase in ['stable','swap']:
        tx,ty,_=map(lambda x:views(x,[0,0]),sample(np.random.default_rng(seed+99999),400,code,phase=='swap'))
        tx+=np.random.default_rng(seed+50000).normal(0,.22,tx.shape)
        f,l=plan(ty,steps)
        tf,tl=plan(encode(tx,w),learned)
        tie=np.random.default_rng(seed+12345).random(f.shape)*1e-8
        for decay in [1.,.95]:
            count=np.zeros(10);total=np.zeros(10)
            for period in ['initial',phase]:
                for t,(j,y) in enumerate(zip(*values[period]),1):
                    count*=decay;total*=decay
                    count[j]+=1;total[j]+=y
                    if (period=='initial' and t==512) or (period!= 'initial' and t in (8,16,32,64,128,256,512)):
                        pred=total/(count+3)
                        pick=(pred[tf]+pred[tl]+tie).argmax(1)
                        yield [seed,phase,decay,0 if period=='initial' else t,(f+l)[np.arange(len(f)),pick].mean(),abs(pred[tl]-l).mean()]
if __name__=='__main__':
    rows=[v for i in range(40) for v in run(i)]
    with open('adaptation.csv','w') as file:
        o=csv.writer(file);o.writerow(['seed','condition','retention','new_trials','reward','MAE']);o.writerows(rows)
    g=defaultdict(list)
    for _,p,d,t,r,e in rows:g[p,d,t].append(r)
    for k,z in g.items():print(k,round(np.mean(z),4))
