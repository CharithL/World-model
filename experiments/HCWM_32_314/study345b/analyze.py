"""Read deterministic per-lifetime records, choose on dev only, and report all 32 tests."""
import sys,math,lzma,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import beta,t
stage,root,parent=sys.argv[1:]
root=Path(root)
cells='A B C D E Cstar T1 T2 T3'.split()
names={'pilot':9,'dev':6,'confirm':9}
def write(rows,file):
    pd.DataFrame(rows).to_csv(root/file,index=False,float_format='%.14g')
def dump(file,s):
    (root/file).write_text(s+'\n')
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
data=[]
for c in range(names[stage]):
    size=256 if stage=='pilot' else 128 if stage=='dev' else 2048 if c<6 else 512
    paths=[root/'batches'/f'{c}_{i}.csv' for i in range(0,size,128)]
    chunks=[p.read_bytes() for p in paths]
    frame=pd.concat([pd.read_csv(p) for p in paths],ignore_index=True)
    assert (frame.cell==c).all() and np.array_equal(frame.life,np.arange(size)) and np.isfinite(frame.values).all()
    assert (frame.aud.between(245000,300000)).all()
    data.append(frame)
    # XZ files retain original headers and numeric strings, one header per file.
    step=4 if stage=='confirm' else len(paths)
    for start in range(0,len(paths),step):
        rows=chunks[start]+b''.join(x.split(b'\n',1)[1] for x in chunks[start+1:start+step])
        dst=root/f'{cells[c]}_{start*128:04d}.csv.xz'
        compressed=lzma.compress(rows,preset=4)
        assert lzma.decompress(compressed)==rows
        dst.write_bytes(compressed)
if stage=='pilot':
    # Finite-sample order statistic 250 of 256 per control.
    vals=[float(np.sort(f.peak)[249]) for f in data[:5]]
    cut=max(2.,max(vals))
    dump('cut.txt',f'{cut:.17g} 4 0 0 0 0 0 0')
    rows=[]
    for c,f in enumerate(data):
        rows.append(dict(cell=cells[c],n=len(f),cut=cut,order250=np.sort(f.peak)[249],any_cross=(f.peak>cut).mean(),
                         exact_by31=(f.firstOracle>cut).mean() if c>=5 else None,local_by31=(f.firstLocal>cut).mean() if c>=5 else None))
    write(rows,'pilot.csv')
    print((root/'pilot.csv').read_text())
elif stage=='dev':
    cut=float(Path(parent).read_text().split()[0])
    rows=[];settings=[];eligible=True
    for tag,count in zip('ABCDEF',[4,5,5,9,3,6]):
        grid=[]
        for k in range(count):
            prefix=f'{tag}{k}_'
            scores=[(d.ref+d[prefix+'gain']).mean() for d in data]
            objective=.1*sum(scores[:5])+.5*scores[5]
            alarm=max(d[prefix+'dur'].mean() for d in data[:5])
            loss=-data[0][prefix+'gain'].mean()
            ok=tag!='F' or (alarm<=.08 and loss<.02)
            grid.append((ok,objective,-k))
            rows.append(dict(tag=tag,index=k,objective=objective,worst_durable=alarm,A_loss=loss,Cstar_gain=data[5][prefix+'gain'].mean(),
                      Cstar_disc=data[5][prefix+'disc'].mean(),eligible=ok,**dict(zip(cells[:6],scores))))
        passed,obj,neg=max(grid)
        eligible&=passed
        settings.append(-neg)
    write(rows,'grid.csv')
    dump('lock.txt',f'{cut:.17g} {[3,5,7][settings[-1]%3]} '+' '.join(map(str,settings)))
    dump('status.txt','CONTROL SCREEN PASSED' if eligible else 'CONTROL SCREEN FAILED - DIAGNOSTIC ONLY')
    print('Indices L1 L2 L3 L4 L5 L6',settings,(root/'status.txt').read_text())
    print(pd.DataFrame(rows).tail(6).to_string(index=False))
else:
    alpha=.05/32
    tests=[]
    def add(label,v,bar=0.,upper=False,prop=False):
        x=np.array(v,dtype=float)
        n=len(x);mean=x.mean();sd=x.std(ddof=1)
        if prop:
            assert np.all((x==0)|(x==1));s=int(x.sum())
            def left(a):return beta.ppf(a,s,n-s+1) if s else 0.
            def right(a):return beta.isf(a,s+1,n-s) if s<n else 1.
            bound=right(alpha) if upper else left(alpha)
            low,high=left(.025),right(.025)
        else:
            step=sd/np.sqrt(n)
            bound=mean+(1 if upper else -1)*t.isf(alpha,n-1)*step
            low,high=mean+np.array([-1.,1.])*t.isf(.025,n-1)*step
        ok=(bound<bar if upper else bound>bar) and (prop or sd>0)
        # Same bootstrap indices within each sample size for all endpoints.
        boot=np.random.default_rng(345200+n)
        samples=np.concatenate([x[boot.integers(n,size=(200,n))].mean(axis=1) for _ in range(50)])
        b0,b1=np.quantile(samples,[.025,.975])
        tests.append(dict(test=len(tests)+1,claim=label,n=n,estimate=mean,sd=sd,bound=bound,side='upper' if upper else 'lower',
                          threshold=bar,passes=bool(ok),lo95=low,hi95=high,bootlo=b0,boothi=b1))
    a=data[0];star=data[5]
    add('C over selective distrust',data[2].L6_gain,.30460333032924813)
    add('Cstar over global',star.L6_gain,.07042958527196891)
    for i in range(5,9):add(cells[i]+' exact discovery',data[i].L6_disc,.5,prop=True)
    for i in range(6,9):add(cells[i]+' over global',data[i].L6_gain)
    add('Correct durable creation',star.L6_correct,.5,prop=True)
    for i in range(5):add(cells[i]+' false creation',data[i].L6_dur,.10,True,True)
    add('A loss',-a.L6_gain,.020,True)
    for name in ['L1','L2','L4','L5','L5M','L5R']:add('Cstar over '+name,star.L6_gain-star[name+'_gain'],.005)
    forks=[]
    for d in ['base','alt']:
        for metric in ['target','random','block','over','loss']:add(d+' '+metric,star[d+'_'+metric])
        s=star.filter(regex='^'+d+'_').rename(columns=lambda k:k.split('_',1)[1])
        assert (s.events==s.hit+s.miss).all() and (s.avail<=s.events).all() and (s.good<=s.avail).all()
        forks.append(dict(direction=d,events=s.events.sum(),archives=s.avail.sum(),correct_prior=s.good.sum(),
                 no_events=(s.events==0).sum(),empty_audit=(s.aud==0).sum(),hits=s.hit.sum(),miss=s.miss.sum(),
                 mean_hit_delay=s.delaySum.sum()/max(1,s.hit.sum()),same_size=s.matched.sum(),target_L1=s.sizeT.sum()/max(1,s.avail.sum()),
                 closest_L1=s.sizeR.sum()/max(1,s.avail.sum()),**{k:s[k].mean() for k in ['target','random','block','over','loss','closest','reset','shamRandom']}))
    assert len(tests)==32
    write(tests,'tests.csv');write(forks,'forks.csv')
    print(pd.DataFrame(tests)[['test','claim','estimate','bound','threshold','passes']].to_string(index=False))
    models=[];detail=[];periods=[]
    for c,d in enumerate(data):
        for col in d.columns:
            if not col.endswith('_gain'):continue
            tag=col[:-5];x=d[col];hw=t.isf(.025,len(d)-1)*x.sem()
            models.append(dict(cell=cells[c],method=tag,n=len(d),score=(d.ref+x).mean(),ref=d.ref.mean(),gain=x.mean(),
                low=x.mean()-hw,high=x.mean()+hw,disc=d[tag+'_disc'].mean() if c>=5 else None,
                durable=d[tag+'_dur'].mean() if tag not in ['L1','L2','L3','wrong','L4'] else None))
        for tag in ['L4','L6']:
            cols=['ord7','ord2','alt7','alt2','p869','p879','p885']
            u=d[[tag+'_'+k for k in cols]].copy();u.columns=cols
            assert np.allclose(u.iloc[:,:4].sum(axis=1),d[tag+'_gain'],atol=1.e-9)
            detail.append(dict(cell=cells[c],method=tag,**u.mean().to_dict(),free_repair=d[tag+'_repairs'].sum()/(len(d)*1097728-d.aud.sum())))
            if c<5:continue
            delay=d[tag+'_delay'].to_numpy();length=d['len'].to_numpy()
            assert (delay<=length).all()
            time=np.where(delay<0,length,delay);survival=1.;median=-1
            for tick in np.unique(delay[delay>=0]):
                survival*=1-(delay==tick).sum()/(time>=tick).sum()
                if survival<=.5:median=tick;break
            periods.append(dict(cell=cells[c],method=tag,median=median,censored=(delay<0).mean(),no_period=(length==0).sum(),
                    short=(length<32768).mean(),disc=d[tag+'_disc'].mean(),exc8=d[tag+'_exc8'].mean(),poor_cal8=d.cal8.mean(),
                    long_disc=d.loc[length>=32768,tag+'_disc'].mean(),ever_created=d.created.mean() if tag=='L6' else None,
                    mean_retrievals=d.retrieved.mean() if tag=='L6' else None))
    assert (star.L6_correct<=star.L6_disc).all()
    write(models,'models.csv');write(detail,'decomposition.csv');write(periods,'discovery.csv')
    group=[]
    for x,y,title in [(1,2,'Performance'),(3,9,'Discovery and transfer'),(10,16,'Selective retention'),(17,22,'Utility'),(23,32,'Causal recovery')]:
        ok=sum(r['passes'] for r in tests[x-1:y])
        group.append(dict(group=title,passed=ok,total=y-x+1,group_pass=ok==y-x+1))
    write(group,'groups.csv')
    print((root/'groups.csv').read_text())
dump('parent.txt','source pilot' if stage=='pilot' else digest(Path(parent)))

