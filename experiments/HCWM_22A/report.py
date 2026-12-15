"""Validate all cells, compute balanced scores, and keep the two panels separate."""
from pathlib import Path

import numpy as np
import pandas as pd
from exact import enumerate_scores

source = Path(__file__).resolve().parent.parent / 'HCWM_22'
s = pd.read_csv('scores.csv')
h = pd.read_csv('histories.csv')
p = pd.read_csv('play.csv')
panels = ['first', 'confirm']
keys = ['panel', 'seed', 'cell', 'gap', 'policy']
policies = 'zero one short sorted last count slope lr map2 ideal blind cycle stay'.split()
cells = 'original retied conditional matched shuffle symmetric stationary switching'.split()
assert not s.duplicated(keys).any()
assert not h.duplicated(['panel','seed','cell','state']).any()
assert not p.duplicated(['panel','seed','scale','policy']).any()
assert len(p) == 2*24*2*9 and set(p.panel)==set(panels) and (p.lives==2048).all()
assert (p.steps.between(p.lives,96*p.lives)).all()
assert (p.sorted4 <= p.eligible4).all() and (p.eligible4 <= p.accept12).all()
assert (p.accept12 <= p.queries).all()
assert (p.loc[p.policy=='oracle','correct']==p.loc[p.policy=='oracle','needed']).all()
assert (h[['n0','n1','n2','n3']].sum(axis=1)==12*h.n).all()
assert set(s.policy)==set(policies) and set(s.panel)==set(h.panel)=={'archive',*panels}
assert (s.iloc[:,5:] >= 0).all().all()
for panel in ['archive',*panels]:
    old = panel=='archive'
    expected_cells = ['original'] if old else cells
    sub = s[s.panel==panel]
    assert len(sub) == 24*len(policies)*(2*len(expected_cells)-int(not old))
    assert set(sub.seed)==set(range(24)) and set(sub.cell)==set(expected_cells)
    assert set(sub.gap)=={0,3} and (sub.loc[sub.cell=='switching','gap']==0).all()
    assert len(h[h.panel==panel])==24*(2*len(expected_cells)+int(not old))

for st, code in enumerate('him'):
    s[code] = s[[code+str(j) for j in range(3)]].sum(axis=1)
    expected = h[h.state==st].set_index(keys[:3]).n
    idx = pd.MultiIndex.from_frame(s[keys[:3]])
    assert np.array_equal(s[code],expected.reindex(idx,fill_value=0))
assert ((s.i>0)&(s.m>0)).all()
size = np.where(s.panel=='archive',512,np.where(s.cell=='symmetric',4096,2048))
assert np.where(s.cell=='switching',s.i+s.m+s.h==size,
                (s.i==size)&(s.m==size)&(s.h==0)).all()
s['match']=(s.i1/s.i+s.m2/s.m)/2
s['opposite']=(s.i2/s.i+s.m1/s.m)/2
s['accept']=(s.i0/s.i+s.m0/s.m)/2
s['net']=s.match-s.opposite
s['healthy_buy']=(s.h1+s.h2)/s.h
assert np.allclose(s.match+s.opposite+s.accept,1)
assert (s.loc[s.cell=='symmetric','net']==0).all()
assert (s.loc[(s.cell=='matched') & s.policy.isin(
    ['zero','one','short','last','count','blind','cycle','stay']), 'net']==0).all()
assert (s.loc[s.cell.isin(['original','retied','conditional','matched','shuffle']) &
              s.policy.isin(['count','blind','cycle','stay']), 'net']==0).all()
assert (h.loc[(h.cell.isin(['original','retied'])) & (h.state==2),'short']==0).all()
fixed = h[h.cell.isin(['original','retied','conditional','matched','shuffle','symmetric'])]
assert (fixed.eligible4==fixed.n).all()
assert (fixed[['e0','e1','e2','e3']].sum(axis=1)==4*fixed.n).all()

# Independent check against both stored tables, including all four reported rates.
controls={1:'ideal',7:'blind',2:'stay',3:'cycle'}
archive=s[s.panel=='archive'].set_index(['seed','policy','gap'])
metrics=['net','match','opposite','accept']
arms={0:'full',1:'signature',2:'bandit'}
historical=[]
for gen,tag in [(150,''),(600,'_600')]:
    old=pd.read_csv(source/f'passive{tag}.csv')
    ref=old[old.arm==-1].copy()
    ref['policy']=ref.member.map(controls)
    ref=ref.set_index(['seed','policy','gap'])
    assert len(ref)==24*4*2 and ref.index.is_unique
    np.testing.assert_allclose(ref[metrics],archive.loc[ref.index,metrics],rtol=0,atol=.00000501)
    assert len(old)==24*(3*8*4+8)
    for filename, factors, var in [('passive',['gap','wipe'],'net'),('lifetimes',['test'],'life')]:
        data=pd.read_csv(source/f'{filename}{tag}.csv')
        d=data[data.arm>=0].copy()
        assert len(d)==24*3*8*4 and not d.duplicated(['seed','arm','member',*factors]).any()
        d['policy']=d.arm.map(arms)
        by=d.groupby(['policy',*factors,'seed'])[var]
        assert (by.count()==8).all()
        for group,x in by.mean().groupby(level=list(range(len(factors)+1))):
            historical.append((gen,var,*group, x.to_numpy()))

# Same bootstrap draws for every paired seed contrast. No pooling across panels.
ids=np.random.default_rng(222019).integers(0,24,size=(20000,24))
def ci(x):
    x=np.asarray(x,float)
    assert x.shape==(24,) and np.isfinite(x).all()
    lo,hi=np.percentile(x[ids].mean(axis=1),[2.5,97.5])
    return [x.mean(),lo,hi]

def save(df,path):
    df.to_csv(path,index=False,float_format='%.8f')

save(pd.DataFrame([[g,v,pol,*([a[0],a[1],None] if v=='net' else [None,None,a[0]]),
                    *ci(a[-1])] for g,v,pol,*a in historical],
                  columns=['generations','metric','policy','gap','wipe','test','mean','lo','hi']),
     'historical.csv')
group=['panel','cell','gap','policy']
summary=[]
for k,d in s.sort_values('seed').groupby(group):
    summary.append([*k,*ci(d.net),d.match.mean(),d.opposite.mean(),d.accept.mean(),
                    d.healthy_buy.mean()])
table=pd.DataFrame(summary,columns=group+['net','lo','hi','match','opposite','accept','healthy_buy'])
save(table,'diagnostic.csv')

exact=enumerate_scores()
save(pd.DataFrame([(*k,v) for k,v in sorted(exact.items())],
                  columns=['cell','policy','exact_net']), 'exact.csv')
for (cell,policy),value in exact.items():
    if policy=='optimal':
        continue
    estimates=table[(table.cell==cell)&(table.policy==policy)&(table.gap==0)&
                    (table.panel!='archive')]
    assert len(estimates)==2 and ((estimates.net-value).abs()<.015).all(), (cell,policy,value)

rows=[]
for (panel,cell,st),d in h.groupby(['panel','cell','state']):
    rows.append([panel,cell,st,d.n.sum(),*[d[c].sum()/d.n.sum() for c in
                 ['zero','one','short','sorted','eligible4']],
                 *[d[f'e{j}'].sum()/d[f'n{j}'].sum() for j in range(4)]])
save(pd.DataFrame(rows,columns=['panel','cell','state','n','zero','one','short','sorted',
                                'eligible4','p0','p1','p2','p3']), 'history_summary.csv')

p['life']=p.steps/p.lives
rows=[]
for (panel,scale,pol),d in p.sort_values('seed').groupby(['panel','scale','policy']):
    rows.append([panel,scale,pol,*ci(d.life),d.errors.sum()/d.steps.sum(),
                 d.bought.sum()/d.healthy.sum(),d.correct.sum()/d.needed.sum(),
                 *[d[j].sum() for j in ['queries','accept12','eligible4','sorted4']]])
save(pd.DataFrame(rows,columns=['panel','scale','policy','life','lo','hi','error_rate',
     'healthy_buy','correct_when_needed','queries','accept12','eligible4','sorted4']), 'play_summary.csv')

contrasts=[]
for panel in panels:
    mat=s[(s.panel==panel)&(s.gap==0)].pivot(index='seed',columns=['cell','policy'],values='net')
    def add(label,v,rule=None):
        est,lo,hi=ci(v)
        verdict='' if rule is None else ('pass' if rule(lo,hi) else 'fail')
        contrasts.append([panel,label,est,lo,hi,verdict])
    add('original short minus ideal',mat['original','short']-mat['original','ideal'],lambda l,h:l>0)
    add('short original minus conditional',mat['original','short']-mat['conditional','short'],lambda l,h:l>.20)
    add('short original minus stationary',mat['original','short']-mat['stationary','short'])
    add('matched lr',mat['matched','lr'],lambda l,h:l>0)
    add('matched map2',mat['matched','map2'])
    add('matched ideal',mat['matched','ideal'])
    add('matched slope',mat['matched','slope'])
    add('stationary lr minus short',mat['stationary','lr']-mat['stationary','short'])
    add('switching map2 minus short',mat['switching','map2']-mat['switching','short'],lambda l,h:l>0)
    add('switching ideal minus short',mat['switching','ideal']-mat['switching','short'])
    for name in policies:
        add('shuffle '+name,mat['shuffle',name],lambda l,h:l>-.03 and h<.03)
    for scale in ['normal','weak']:
        live=p[(p.panel==panel)&(p.scale==scale)].pivot(index='seed',columns='policy',values='life')
        for x,y in [('ideal','window01'),('window01','window_all'),('window01','cycle')]:
            add(f'{scale} life {x} minus {y}',live[x]-live[y])

out=pd.DataFrame(contrasts,columns=['panel','contrast','mean','lo','hi','criterion'])
save(out,'contrasts.csv')
print('Archived baseline rows verified: 192 per generation table.')
print('Matched invariants, symmetric nulls and independent enumeration checks passed.')
print(out[out.criterion!=''].to_string(index=False))
