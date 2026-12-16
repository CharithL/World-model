"""Seed-level comparisons, controlling secondary familywise error."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import t
from study333.report import pack
from .design import SEEDS,CELLS
from .agents import METHODS
from .chart import plot

BOOT = np.random.default_rng(5730000).integers(SEEDS,size=(10000,SEEDS))


def stats(x):
    a = np.asarray(x)
    assert len(x)==SEEDS and np.isfinite(x).all()
    mean = a.mean()
    se = a.std(ddof=1)/np.sqrt(SEEDS)
    half = t.ppf(.975,SEEDS-1)*se
    lo,hi = np.quantile(a[BOOT].mean(1),[.025,.975])
    return dict(mean=mean,low=mean-half,high=mean+half,se=se,
                boot_low=lo,boot_high=hi,positive=int((a>0).sum()))


def tests(c,threshold):
    specs = [("original_over_two",threshold,False),("original_over_frozen",0.,False),
             ("less_failure_spend",0.,False),("early_restored_use",0.,False),
             ("late_identity",.75,False),("original_over_token_only",0.,False),
             ("sham_over_packet",0.,False),("original_over_direct",0.,False),
             ("original_over_count_three",0.,False),("original_over_exchange",0.,False),
             ("sham_over_two",-.0025,False)]
    rows = []
    for key,target,equiv in specs:
        s = stats(c[key])
        d = target-abs(s['mean']) if equiv else s['mean']-target
        p = t.sf(d/s['se'],SEEDS-1) if s['se'] else float(d<=0)
        rows.append(dict(contrast=key,test='equivalence' if equiv else 'gain',margin=target,p=p,**s))
    rows[0]['adjusted'] = rows[0]['p']
    prev = 0.
    for i,r in enumerate(sorted(rows[1:],key=lambda a:a['p'])):
        prev = max(prev,min(1.,(len(rows)-1-i)*r['p']))
        r['adjusted'] = prev
    for r in rows:
        r['crossed'] = r['adjusted']<=.05
        r['passed'] = rows[0]['crossed'] and r['crossed']
    return pd.DataFrame(rows)


def contrasts(scores,parts,beliefs,delays):
    table = scores.set_index(['seed','cell','method']).net.unstack()
    np.testing.assert_array_equal(table.three,table.passive)
    original = table.xs('repeat_alone',level='cell')
    sham = table.xs('sham_alternate',level='cell')
    c = {'original_over_'+k:original.three-original[k] for k in original
         if k not in ('three','passive')}
    c['sham_over_packet'] = sham.three-sham.packet_only
    c['sham_over_two'] = sham.three-sham.two
    t = parts[parts.cell=='repeat_alone'].set_index(['seed','part','method'])
    def view(name,field):
        return t.xs(name,level='part')[field].unstack()
    checks = view('failed','check')
    restored = view('restore_early','port_a')
    c.update(less_failure_spend=checks.two-checks.three,
             early_restored_use=restored.three-restored.two)
    late = beliefs[beliefs.part=='fail_late'].set_index(['seed','cell']).correct.unstack()
    c['late_identity'] = late.mean(axis=1)
    for cell in CELLS:
        c['late_identity_'+cell] = late[cell]
        b = table.xs(cell,level='cell')
        c[cell+'_over_two'] = b.three-b.two
        c[cell+'_over_frozen'] = b.three-b.frozen
    for name in ['start','failed','restored','restore_early','restore_late']:
        v = view(name,'net')
        c[name+'_over_two'] = v.three-v.two
        c[name+'_over_frozen'] = v.three-v.frozen
    for event in ('failure','restoration'):
        x = delays[delays.event==event].set_index(['seed','method']).bin_end.unstack()
        c[event+'_capped_bins_earlier'] = x.two-x.three
    # Decompose the 3.38 diagonal contrast on each policy's excess over frozen.
    for method in ['two','three']:
        x = (table[method]-table.frozen).unstack()
        sa,s0 = x.sham_alternate,x.sham_alone
        ra,r0 = x.repeat_alternate,x.repeat_alone
        c[method+'_backup'] = .5*((sa-s0)+(ra-r0))
        c[method+'_sham'] = .5*((sa-ra)+(s0-r0))
        c[method+'_interaction'] = (sa-s0)-(ra-r0)
        c[method+'_diagonal'] = sa-r0
        np.testing.assert_allclose(c[method+'_diagonal'],c[method+'_backup']+c[method+'_sham'],
                                   atol=1.e-12)
    return pd.DataFrame(c)


def report(out):
    keys = ['scores','parts','beliefs','curves','delays']
    def read(key):
        return pd.concat([pd.read_csv(out/f'{key}{i:02}.csv',keep_default_na=False)
                          for i in range(SEEDS)],ignore_index=True)
    scores,parts,beliefs,curves,delays = [read(k) for k in keys]
    assert [len(z) for z in (scores,parts,beliefs,curves,delays)]==[
        SEEDS*n for n in (4*(len(METHODS)+1),4*8*len(METHODS),32,64,4)]
    for frame,cols,name in [(scores,['cell','method'],'scores'),
                            (parts,['cell','part','method'],'phases'),
                            (beliefs,['cell','part'],'identity'),
                            (curves,['cell','event','end'],'trajectory')]:
        frame.drop(columns='seed').groupby(cols).mean().to_csv(out/f'{name}.csv')
    plot(curves,out)
    delays.to_csv(out/'lag_by_seed.csv',index=False)
    times = []
    for (event,method),d in delays.groupby(['event','method']):
        times.append(dict(event=event,method=method,median=d.bin_end.median(),
                          q1=d.bin_end.quantile(.25),q3=d.bin_end.quantile(.75),
                          censored=d.censored.sum()))
    pd.DataFrame(times).to_csv(out/'latency.csv',index=False)
    c = contrasts(scores,parts,beliefs,delays)
    c.to_csv(out/'paired.csv')
    intervals = pd.DataFrame([dict(contrast=k,**stats(c[k])) for k in c])
    intervals.to_csv(out/'intervals.csv',index=False)
    subset = intervals.contrast.str.startswith(('two_','three_'))
    intervals.loc[subset].to_csv(out/'factorial.csv',index=False)
    results = tests(c,float(np.loadtxt(out/'threshold.txt')))
    results.to_csv(out/'criteria.csv',index=False)
    with open(out/'decision.txt','w') as f:
        print('primary',bool(results.passed.iloc[0]),file=f)
        print('secondary',int(results.passed.iloc[1:].sum()),'of 10',file=f)
        print('functional criteria',bool(results.passed.iloc[:5].all()),file=f)
        print('both evidence ablations',bool(results.passed.iloc[5:7].all()),file=f)
        print('both simpler comparators',bool(results.passed.iloc[7:9].all()),file=f)
        print('exchange',bool(results.passed.iloc[9]),file=f)
        print('sham noninferiority',bool(results.passed.iloc[10]),file=f)
        print('independent Level 9 unverified',file=f)
    for i in range(0,SEEDS,4):
        group = [out/f'{k}{s:02}.csv' for s in range(i,i+4) for k in keys]
        group.extend(out/f'state{s:02}.npz' for s in range(i,i+4))
        pack(out,f'seeds{i:02}-{i+3:02}.zip',group)


if __name__=='__main__':
    report(Path(sys.argv[1]))
