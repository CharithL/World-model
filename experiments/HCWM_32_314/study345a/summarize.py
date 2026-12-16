"""Aggregate paired seeds only after all fixed paths complete. Preserve the raw rows."""
import csv, sys, math, lzma
from pathlib import Path
from statistics import fmean, stdev, median
from collections import Counter
from scipy.stats import t

raw, out = map(Path,sys.argv[1:])
N = 1097728
cells = ['A','B','C','D','E','Cstar']
methods = 'online informed oracle distrust global online_distrust online_global signed unsigned'.split()
prices = ['865','875','885','895']
header = 'cell id seed audits changed changed_free audit_sum changed_audit_sum changed_online_sum changed_ref_sum'.split()
header += methods+[a+b for a in prices for b in ('_free_sum','_best_sum','_taken','_pred_sum','_true_sum')]
header += 'correct confidence location_brier repair_brier'.split()
event_cols='cell id start changed duration'.split()+[s+f for s in ('informed','blind') for f in ('_initial_log_odds','_delay','_already_wrong','_false_entries')]
bin_cols='cell id bin n predicted actual'.split()
def write(name,head,rows):
    with (out/name).open('w',newline='') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow(head.split() if isinstance(head,str) else head)
        w.writerows(rows)
def save(name,head,rows):
    with lzma.open(out/(name+'.csv.xz'),'wt',preset=4,newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)
def km(delays):
    # Discrete Kaplan-Meier, events at a duration precede censorings at that duration.
    counts=Counter(delays)
    surv,at=1.,len(delays)
    for dt in sorted({d for d,_ in delays}):
        deaths=counts[dt,True]
        surv*=1-deaths/at
        if surv<=.5:return dt
        at-=deaths+counts[dt,False]
    return 'unresolved'
def mean(v):return fmean(v) if v else ''
def average(rows,key):return fmean(r[key] for r in rows)
def ratio(n,d):return n/d if d else ''

parts=[raw/('batch_'+str(100+b)+'.csv') for b in range(32)]
assert sorted(raw.glob('batch_*.csv'))==parts
data={c:{'L':[],'B':[],'E':[]} for c in cells}
for part in parts:
    with part.open() as f:
        for tag,*r in csv.reader(f):
            data[r[0]][tag].append(r)
summary=[];cal=[];gates=[];offers=[];delays=[];seen=set();total=0
with (out/'ceilings.csv').open() as file:
    U={row['contrast']:float(row['points']) for row in csv.DictReader(file)}
for c in cells:
    rows=data[c]['L'];bins=data[c]['B'];events=data[c]['E']
    assert [int(r[1]) for r in rows]==list(range(2048))
    assert all(len(r)==len(header) for r in rows)
    assert all(len(r)==len(event_cols) for r in events)
    assert all(len(r)==len(bin_cols) for r in bins)
    save(c+'_lives',header,rows)
    save(c+'_bins',bin_cols,bins)
    if events:save(c+'_transitions',event_cols,events)
    ds=[]
    for r in rows:
        assert r[2] not in seen
        seen.add(r[2])
        d=dict(zip(header[3:],map(float,r[3:])))
        assert all(math.isfinite(x) for x in d.values())
        n=N-d['audits']
        assert n>0 and n<N and d['online']==d['875_free_sum']
        d['free']=n
        for m in methods:
            d[m]=100*((d[m]+d['audit_sum'])/N-.002)
        assert max(d[m] for m in methods)<=d['oracle']+1e-6
        for m in ['correct','confidence','location_brier','repair_brier']:d[m]/=N
        ds.append(d)
    def agg(k):return math.fsum(d[k] for d in ds)
    total+=len(ds)*N
    assert sum(int(r[3]) for r in bins)==len(ds)*N
    for j in range(10):
        xx=[r for r in bins if int(r[2])==j]
        n=sum(int(r[3]) for r in xx)
        if n:cal.append([c,j,n,math.fsum(float(r[4]) for r in xx)/n,math.fsum(float(r[5]) for r in xx)/n])
    for pr in prices:
        num=agg(pr+'_taken')
        offers.append([c,int(pr)/1000,num/agg('free'),100*(agg(pr+'_free_sum')/agg('free')-.002),
                       100*(agg(pr+'_best_sum')-agg(pr+'_free_sum'))/agg('free'),
                       ratio(agg(pr+'_pred_sum'),num),ratio(agg(pr+'_true_sum'),num)])
    cn=agg('changed')
    summary.append([c,len(rows),int(agg('audits')),int(cn),*[average(ds,m) for m in methods],
                    *[average(ds,m) for m in ('correct','confidence','location_brier','repair_brier')],
                    100*((agg('changed_audit_sum')+agg('changed_online_sum'))/cn-.002) if cn else '',
                    100*(agg('changed_online_sum')-agg('changed_ref_sum'))/cn if cn else ''])
    if c in ('C','Cstar'):
        ref='distrust' if c=='C' else 'global'
        u=U['C_distrust' if c=='C' else 'Cstar_sign']
        paired=[d['online']-d[ref] for d in ds]
        a=fmean(paired);h=float(t.ppf(.9875,len(ds)-1))*stdev(paired)/math.sqrt(len(ds))
        passed=u>0 and a-h>0 and h<=a/4
        gates.append([c,ref,u,a,a-h,a+h,h,a/u,passed,a/2 if passed else ''])
    if events:
        for direction in (1,0):
            es=[dict(zip(event_cols[2:],map(float,r[2:]))) for r in events if int(r[3])==direction]
            for pre in ['informed','blind']:
                ts=[int(e[pre+'_delay']) for e in es];valid=[x for x in ts if x>=0]
                time=[(v if v>=0 else int(e['duration']),v>=0) for v,e in zip(ts,es)]
                assert all(a<=e['duration'] for (a,_),e in zip(time,es))
                delays.append([c,'enter' if direction else 'return',pre,len(es),len(valid),len(ts)-len(valid),
                               km(time),median(valid) if valid else '',mean(valid),median(e[pre+'_initial_log_odds'] for e in es),
                               int(sum(e[pre+'_already_wrong'] for e in es)),
                               int(sum(e[pre+'_false_entries'] for e in es)),len(rows)-len(set(r[1] for r in events))])
assert len(seen)==12288 and total==13488881664 and len(gates)==2
write('scores.csv',['cell','lives','audits','changed_trials']+methods+['location_accuracy','confidence','location_brier','repair_brier','changed_net','changed_delta_vs_distrust'],summary)
write('calibration.csv','cell decile count mean_predicted mean_true',cal)
write('choices.csv','cell price coverage free_net_pts loss_to_oracle_free_pts mean_selected_forecast mean_selected_truth',offers)
write('gates.csv','cell reference U mean_delta ci_low ci_high halfwidth fraction_of_U pass future_target',gates)
write('detection.csv','cell direction filter changes detected censored KM_median detected_median detected_mean median_start_log_odds already_wrong false_entries lives_without_switch',delays)
print('decisions',total,'gates',gates)
