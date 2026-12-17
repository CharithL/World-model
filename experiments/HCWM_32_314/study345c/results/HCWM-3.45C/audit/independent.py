"""Post-run read-only cross-check. No study modules are imported or executed."""
import csv
import hashlib
import itertools
import lzma
import math
import statistics as st
from pathlib import Path
from scipy.special import betainc
from scipy.optimize import brentq
from scipy.stats import binom

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'output'
names='A B C D E Cstar T1 T2 T3'.split()
pairs=[(0,4)]*6+[(1,3),(2,3),(0,5)]
methods='locked recheck refit direct'.split()
cases='clean omission intrusion misplaced'.split()

def write(name,rows):
    with (HERE/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def sha(data): return hashlib.sha256(data).hexdigest()
def check(name,count):
    entries=(OUT/name).read_text().splitlines()
    assert len(entries)==count
    for line in entries:
        h,p=line.split('  ')
        raw=(OUT/p).read_bytes()
        assert sha(raw)==h
        if name=='raw.sha256':
            assert raw==lzma.decompress((OUT/'records'/(Path(p).name+'.xz')).read_bytes())
    print(name,count,'verified',sha((OUT/name).read_bytes()))
check('manifest.sha256',134)
check('raw.sha256',124)

def read(path):
    with path.open() as src:
        yield from csv.DictReader(src)
def records(panel,c):
    n=2048 if panel=='natural' and c<6 else 512
    for start in range(0,n,128):
        chunk=list(read(OUT/'batches'/f'{panel}_{c}_{start}.csv'))
        expect=[(i,'','') for i in range(start,start+128)] if panel=='natural' else list(itertools.product(range(start,start+128),cases,methods))
        assert [(int(x['life']),x.get('case',''),x.get('method','')) for x in chunk]==expect
        for row in chunk:
            assert int(row['cell'])==c
            yield {k:(v if k in ['case','method'] else float(v) if '.' in v or 'e' in v else int(v)) for k,v in row.items()}
# Reconstruct only symbol identities, regimes and injection positions, without drawing
# any new lives, scores, calibration outcomes or policy samples.
MASK=(1<<64)-1
def mix(x):
    x=(x+0x9e3779b97f4a7c15)&MASK
    x=(x^(x>>30))*0xbf58476d1ce4e5b9&MASK
    x=(x^(x>>27))*0x94d049bb133111eb&MASK
    return x^(x>>31)
def sequence(ph,c,i,role):
    x=mix(0x6b9423a5c41de917^(ph<<52)^(c<<44)^(i<<12)^role)
    while True:
        yield (mix(x)>>11)/(1<<53)
        x=(x+0x9e3779b97f4a7c15)&MASK
def permutation(ph,c,i):
    r=sequence(ph,c,i,1)
    k=list(range(9))
    for a in range(8,0,-1):
        b=int(next(r)*(a+1))
        k[a],k[b]=k[b],k[a]
    return k
def twomask(c,order):return sum(1<<order.index(k) for k in pairs[c])
def schedule(c,i):
    if c in (0,1,4):return bytes(1072)
    r=sequence(45,c,i,4)
    state=next(r)<.5
    z=bytearray([state,state])
    for _ in range(535):
        state ^= (next(r)<1/67)
        z.extend([state,state])
    return bytes(z)
def choose(items,r):return items[int(next(r)*len(items))]
def prob(k,p):return math.comb(8,k)*p**k*(1-p)**(8-k)
mass=[(prob(k,.42)+prob(k,.18))/2 for k in range(9)]
base=[.08*(prob(k,.42)/(2*mass[k])-.5) for k in range(9)]
def kl(p,q):return p*math.log(p/q)+(1-p)*math.log((1-p)/(1-q))
tab=[]
for c in range(5,9):
    a,b=pairs[c]
    for i,j in [(a,b),(b,a)]:
        t=base[i]+min(1,mass[j]/mass[i])*(base[j]-base[i])
        assert t*base[i]<0 and abs(t)>.005
        info=256*mass[i]*st.mean(kl(.87+u*t,.87+u*base[i]) for u in [1,-1])
        tab.append(dict(cell=names[c],symbol=i,mass=mass[i],ordinary=base[i],altered=t,
                        altered_margin=abs(t)-.005,ideal_nats_per_altered_batch=info,
                        expected_oracle_points_over_restricted_half_altered=37.5*mass[i]*(abs(t)-.005)))
write('law',tab)

nat={}; pro={}; contexts=[]; late=[]; nwrong=0
for c in range(9):
    nat[c]=list(records('natural',c))
    for d in nat[c]:
        i=d['life']; b=d['birth']; target=d['target']; initial=d['initial']
        order=permutation(45,c,i)
        assert twomask(c,order)==target
        path=schedule(c,i)
        start=path.find(b'\x01'); stop=path.find(b'\x00',start) if start!=-1 else 0
        assert start==d['onset'] and (0 if start==-1 else (1072 if stop==-1 else stop)-start)==d['duration']
        assert (b==-1)==(initial==-1)
        assert d['altered']==(path[b-1] if b>0 else 0)
        if b==1072: late.append((c,i))
        horizon=min(128,1072-b) if b>=0 else 0
        for p in methods:
            v=lambda s:d[p+'_'+s]
            assert v('npost')==horizon
            assert v('stable')==int(v('hit')>=4 and v('end_exact')==1)
            assert v('edited')==int(v('first_edit')>0)==int(v('adds')+v('drops')>0)
            assert abs(v('gain')-math.fsum(v(k) for k in ('ordinary_pair','ordinary_other','altered_pair','altered_other')))<1e-10
            if v('hit')>0:
                assert 4<=v('behavior')<=v('hit')<=horizon
                assert sum(path[b+v('hit')-4:b+v('hit')])==4
            if v('behavior')>0:
                assert 4<=v('behavior')<=horizon and sum(path[b+v('behavior')-4:b+v('behavior')])==4
            if v('first_edit')>0:
                assert b>0 and v('first_edit')>b and v('old')==initial
                assert ((v('old')^target).bit_count()>(v('new')^target).bit_count())==v('closer')
                if p!='refit':
                    assert (v('new')^v('old'))==1<<v('k')
                    assert ((v('new')>>v('k'))&1)==v('first_add')
                    assert (v('screen')>3 if v('first_add') else v('screen')<-.90)
                    if p=='recheck':
                        assert (v('validation')>1.5 if v('first_add') else v('validation')<-.75)
            else: assert v('final_mask')==initial
            if p=='recheck':
                assert v('proposals')-v('rejected')-v('expired')-v('adds')-v('drops') in [0,1]
            if initial!=target and v('stable'):
                assert v('edited') and b<v('first_edit')<=b+v('hit')-4
        assert d['locked_final_mask']==initial and d['locked_edited']==0
        if not d['recheck_edited']:
            for k in ('gain','postgain','behavior','hit','stable','reuse','active','durable','delay','exact_steps','final_mask'):
                assert d['locked_'+k]==d['recheck_'+k]
        if c<5: continue
        cohort=('never' if b<0 else 'ordinary' if not d['altered'] else 'right' if initial==target else 'wrong')
        t=d['recheck_first_edit']
        if t>0:
            assert d['fork_n']==min(32,1072-t)
            assert (d['other']>=0)==d['matched']
            if d['matched']:
                assert d['other']!=d['recheck_k'] and ((initial>>d['other'])&1)!=d['recheck_first_add']
        contexts.append(dict(cell=names[c],life=i,cohort=cohort,
                       initial_hamming=(target^initial).bit_count() if b>0 else None,
                       altered_in_followup=sum(path[b:b+horizon]) if b>0 else 0,
                       altered_at_first_edit=path[t-1] if t>0 else None,
                       altered_in_fork=sum(path[t:t+32]) if t>0 else None,
                       first_raw_symbol=order[d['recheck_k']] if t>0 else None,
                       first_edit_in_followup=int(t>0 and t<=b+horizon),
                       first_edit_moved_closer=d['recheck_closer'] if t>0 else None,
                       redirected_closer=int(((initial^(1<<d['other']))^target).bit_count()<(initial^target).bit_count()) if d['matched'] else None))
    if c<5:continue
    pro[c]=list(records('probe',c))
    for i in range(512):
        order=permutation(46,c,i); target=twomask(c,order)
        r=sequence(46,c,i,9)
        missing=choose([k for k in range(9) if target&(1<<k)],r)
        extra=choose([k for k in range(9) if mass[order[k]]>=.04 and not target&(1<<k)],r)
        for d in pro[c][i*16:i*16+16]:
            assert (target,missing,extra)==(d['target'],d['missing'],d['intruder'])
            fault=cases.index(d['case'])
            expect=target ^ ((1<<missing) if fault in [1,3] else 0) ^ ((1<<extra) if fault in [2,3] else 0)
            assert d['initial']==expect
            assert d['retained']==int(d['hit']>=4 and d['final_mask']==target)
            assert d['edited']==int(d['adds']+d['drops']>0)
            if d['method']=='locked':assert d['final_mask']==expect and d['edited']==0
            if d['retained'] and fault:assert d['edited'] and d['first_edit']<=d['hit']-4
write('contexts',contexts)
print('Natural lives',sum(map(len,nat.values())),'controlled futures',sum(map(len,pro.values()))//16)
print('Last possible birth cases',late)
print('Permutation, switches, injection sites, follow-up, hits, edits, first-write thresholds, gain components and no-write observables verified.')

# Evaluate the plan directly, using binomial tail inversion and Student tail
# inversion with the regularized incomplete beta integral.
def inverse_tail(df,q):
    return brentq(lambda x:0.5*betainc(df/2,.5,df/(df+x*x))-q,0,100,xtol=1e-14)
def prop_limit(n,k,alpha,upper):
    if upper:
        if k==n:return 1.
        return brentq(lambda p:binom.cdf(k,n,p)-alpha,0,1,xtol=1e-15)
    if k==0:return 0.
    return brentq(lambda p:binom.sf(k-1,n,p)-alpha,0,1,xtol=1e-15)
out=[]
def evaluate(label,values,threshold=0.,upper=False,single=False):
    values=list(values)
    n=len(values); assert n>1
    mu=st.fmean(values); sd=st.stdev(values)
    num=sum(values) if single else None
    if single:assert set(values)<={0,1}
    def lim(q,up):
        if single:return prop_limit(n,num,q,up)
        return mu+(1 if up else -1)*inverse_tail(n-1,q)*sd/math.sqrt(n)
    bound=lim(1/700,upper)
    decision='INCONCLUSIVE' if n<64 or (not single and sd==0) else 'PASS' if (bound<threshold if upper else bound>threshold) else 'FAIL'
    out.append(dict(test=len(out)+1,independent_endpoint=label,n=n,events=num,estimate=mu,sd=sd,bound=bound,
               side='upper' if upper else 'lower',threshold=threshold,decision=decision,low95=lim(.025,False),high95=lim(.025,True),binary=int(single)))
for c in [5,7]:
    w=[x for x in nat[c] if x['birth']>0 and x['altered'] and x['target']!=x['initial']]
    r=[x for x in nat[c] if x['birth']>0 and x['altered'] and x['target']==x['initial']]
    evaluate(names[c]+' natural retained',(int(x['recheck_hit']>=4 and x['recheck_end_exact']) for x in w),.20,single=True)
    evaluate(names[c]+' paired behavior',((x['recheck_behavior']>=4)-(x['locked_behavior']>=4) for x in w))
    evaluate(names[c]+' paired postcommit reward',(x['recheck_postgain']-x['locked_postgain'] for x in w))
    evaluate(names[c]+' changed after correct',(int(x['recheck_first_edit']>0) for x in r),.1,True,True)
for c in [5,7]:
    for case in cases:
        q=[x for x in pro[c] if x['method']=='recheck' and x['case']==case]
        if case=='clean': evaluate(names[c]+' clean edit',(int(x['first_edit']>0) for x in q),.1,True,True)
        else:evaluate(names[c]+' '+case,(int(x['hit']>=4 and x['final_mask']==x['target']) for x in q),.25 if case=='misplaced' else .5,single=True)
for c in [5,7]:
    e=[x for x in nat[c] if x['recheck_first_edit']>0]
    evaluate(names[c]+' edited minus no write',(x['fork_sham'] for x in e))
    evaluate(names[c]+' edited minus redirected',(x['fork_random'] for x in e if x['other']>=0))
for c,other,bar in [(5,'refit',0),(7,'refit',0),(7,'locked',0),(5,'locked',-.005)]:
    evaluate(names[c]+' whole life minus '+other,(x['recheck_gain']-x[other+'_gain'] for x in nat[c]),bar)
for c,bar in [(2,.30460333032924813),(5,.07042958527196891),(6,0),(7,0),(8,0)]:
    evaluate(names[c]+' whole life minus restricted',(x['recheck_gain'] for x in nat[c]),bar)
for c in range(5):
    evaluate(names[c]+' false durable',(x['recheck_durable'] for x in nat[c]),.10,True,True)
evaluate('A loss',(-x['recheck_gain'] for x in nat[0]),.02,True)
original=list(read(OUT/'tests.csv'))
assert len(out)==len(original)==35
for a,b in zip(out,original):
    for key in ['test','n','decision','side','binary']:assert str(a[key])==b[key],(a,b)
    a['max_abs_error']=max(abs(a[k]-float(b[k])) for k in ['estimate','sd','bound','threshold','low95','high95'])
    assert a['max_abs_error']<1e-11,(a,b)
    a['matches']=True
for row,l,h in zip(read(OUT/'groups.csv'),[0,8,16,20,24,29],[8,16,20,24,29,35],strict=True):
    count=[t['decision'] for t in out[l:h]]
    assert int(row['n'])==h-l and str(all(x=='PASS' for x in count))==row['group_pass']
    for col,flag in [('passed','PASS'),('failed','FAIL'),('inconclusive','INCONCLUSIVE')]:
        assert int(row[col])==count.count(flag)
write('independent_tests',out)
print('35/35 decision and interval checks passed. Six group checks passed. Maximum absolute difference',max(x['max_abs_error'] for x in out))
for result in ['PASS','FAIL','INCONCLUSIVE']:
    print(result,[x['test'] for x in out if x['decision']==result])

