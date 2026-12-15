"""Paired summaries, predeclared decisions, reference model checkpoints."""
import hashlib
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from data import WORLDS

work,dest=map(Path,sys.argv[1:])
def collect(prefix,file):
    data=pd.concat([pd.read_csv(work/f'{prefix}{i}.csv',keep_default_na=False,na_values=[''],float_precision='round_trip')
                    for i in range(32)],ignore_index=True)
    assert set(data.world.drop_duplicates()) in (set(WORLDS),set(WORLDS)|{'reference'})
    data.to_csv(dest/file,index=False,float_format='%.10g')
    return data

m=collect('m','metrics.csv')
c=collect('c','decisions.csv')
t=collect('t','training.csv')
assert len(c)==32*4 and len(m)==32*(4*7+9) and len(t)==32*18
assert not m.duplicated(['seed','world','arm']).any()
assert not c.duplicated(['seed','world']).any()
assert (m.switch.dropna().abs()<=1.).all() and (m.life.dropna().between(1,96)).all()
assert ((m[m.arm=='deployed'].loss>0)).all()
assert (m[m.world=='null'].matched.abs()<1e-14).all()
assert (m[(m.world.isin(['missing','joint'])) & m.arm.isin(
    ['core','sham','base','swap_x'])].matched.abs()<1e-14).all()
for f in ['matched','legacy','switch','shuffled','life','weak','loss']:
    assert m.loc[m.arm=='deployed',f].notna().all()
assert not t.duplicated(['seed','world','arm']).any()
assert (t.groupby(['seed','key_hash',t.arm=='supervised']).weights_hash.nunique()==1).all()

# Preserve deployed and two reference models exactly. Fixed dates for byte replay.
for j in range(0,32,2):
    with zipfile.ZipFile(dest/f'models_{j:02d}_{j+1:02d}.zip','w') as z:
        for i in [j,j+1]:
            f=work/f'model{i:02d}.npz'
            with np.load(f) as models:
                assert models['index'][0]==i
                for w in [*WORLDS,'direct','supervised']:
                    if w in WORLDS:
                        arm=c[(c.seed==i)&(c.world==w)].iloc[0].deployed
                        row=t[(t.seed==i)&(t.world==w)&(t.arm==arm)]
                    else:
                        row=t[(t.seed==i)&(t.arm==w)]
                    digest=hashlib.sha256(b''.join(models[f'{w}_{k}'].tobytes() for k in range(4)))
                    assert len(row)==1 and digest.hexdigest()==row.iloc[0].weights_hash
            z.writestr(zipfile.ZipInfo(f.name),f.read_bytes())

ids=np.random.default_rng(23171).integers(16,size=(20000,16))
def ci(series):
    v=np.array(series,float)
    assert v.shape==(16,) and np.isfinite(v).all()
    lo,hi=np.percentile(v[ids].mean(axis=1),[2.5,97.5])
    return v.mean(),lo,hi

rows=[]
for (panel,w,arm),q in m.groupby(['panel','world','arm']):
    for name in ['loss','switch','matched','legacy','shuffled','wipe','life','weak',
                 'life_buy','weak_buy','probe','untrained_probe','target_loss','random_loss']:
        if q[name].notna().any():
            rows.append((panel,w,arm,name,*ci(q[name])))
summary=pd.DataFrame(rows,columns=['panel','world','arm','metric','mean','lo','hi'])
summary.to_csv(dest/'summary.csv',index=False,float_format='%.8f')

rules,contrasts,routes=[],[],[]
for panel in ['first','confirm']:
    ref=m[(m.panel==panel)&(m.world=='reference')].set_index(['seed','arm']).sort_index()
    def contrast(w,name,v,cut=None):
        mean,lo,hi=ci(v)
        contrasts.append((panel,w,name,mean,lo,hi))
        if cut is not None:
            rules.append((panel,w,name,'lower bound >',cut,lo,lo>cut))
    def refval(arm,metric='switch'):
        return ref.xs(arm,level=1)[metric]
    contrast('reference','supervised vs zero',refval('supervised')-refval('zero'),0)
    contrast('reference','supervised vs map2',refval('supervised')-refval('map2'))
    contrast('reference','direct vs zero',refval('direct')-refval('zero'))
    for w in WORLDS:
        required=w in ['missing','joint']
        q=c[(c.panel==panel)&(c.world==w)].sort_values('seed')
        assert len(q)==16
        if required:
            assert (q.target.value_counts().reindex(range(8))==2).all()
        admitted=int(q.expand.sum())
        success=int(((q.expand==1)&(q.target==q.pick)).sum()) if required else 16-admitted
        routes.append((panel,w,int(q.screen.sum()),admitted,success,
                       *[int((q.target==q[a]).sum()) if required else None
                         for a in ['pick','marginal','counts']]))
        k=14 if required else 15
        rules.append((panel,w,'correct deployment count','count >=',k,success,success>=k))
        sub=m[(m.panel==panel)&(m.world==w)].set_index(['seed','arm']).sort_index()
        def val(arm,metric):
            return sub.xs(arm,level=1)[metric]
        def delta(left,right,col):
            return val(left,col)-val(right,col)
        contrast(w,'base minus core loss',delta('base','core','loss'),.001 if w=='known' else None)
        contrast(w,'core minus deployed loss',delta('core','deployed','loss'),.001 if required else None)
        contrast(w,'sham minus deployed loss',delta('sham','deployed','loss'),.001 if required else None)
        contrast(w,'core minus candidate loss',delta('core','candidate','loss'))
        for met in ['switch','life','matched','weak']:
            contrast(w,'deployed minus core '+met,delta('deployed','core',met),
                     0 if required and met!='weak' else None)
            contrast(w,'candidate minus swap_x '+met,delta('candidate','swap_x',met))
            contrast(w,'swap_b minus swap_x '+met,delta('swap_b','swap_x',met),
                     0 if required and met=='switch' else None)
        contrast(w,'deployed vs zero',val('deployed','switch')-refval('zero'))
        contrast(w,'deployed vs high matched',val('deployed','matched')-refval('high','matched'))
        contrast(w,'deployed vs cycle life',val('deployed','life')-refval('cycle','life'))
        contrast(w,'deployed vs bayes life',val('deployed','life')-refval('bayes','life'))
        contrast(w,'trained minus untrained probe',val('candidate','probe')-
                 val('candidate','untrained_probe'),0 if required else None)
        contrast(w,'target minus random damage',val('candidate','target_loss')-
                 val('candidate','random_loss'),0 if required else None)
        shuffled=val('deployed','shuffled')
        mean,lo,hi=ci(shuffled)
        worst=max(abs(lo),abs(hi))
        rules.append((panel,w,'shuffled null','max abs bound <',.03,worst,worst<.03))
for filename,records,columns in [
    ('contrasts',contrasts,'panel world contrast mean lo hi'),
    ('routing',routes,'panel world screened expanded correct_deployment residual_pick marginal_pick conditional_count_pick'),
    ('checks',rules,'panel world criterion rule threshold observed passed')]:
    tab=pd.DataFrame(records,columns=columns.split())
    tab.to_csv(dest/(filename+'.csv'),index=False,float_format='%.8f')
    if filename!='contrasts':
        print(tab.to_string(index=False))
