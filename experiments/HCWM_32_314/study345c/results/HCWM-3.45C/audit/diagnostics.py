"""Descriptive exploration after the registered run. No new hypothesis tests."""
from pathlib import Path
import pandas as pd
import numpy as np
base=Path(__file__).resolve().parent
src=base.parent/'output'
def save(name,rows):
    pd.DataFrame(rows).to_csv(base/(name+'.csv'),index=False,float_format='%.12g')
def input_csv(panel):
    return pd.concat([pd.read_csv(p,float_precision='round_trip') for p in sorted((src/'batches').glob(panel+'_*.csv'))],ignore_index=True)
x=input_csv('natural')
x=x[x.cell>=5].copy()
x.cell=x.cell.map({5:'Cstar',6:'T1',7:'T2',8:'T3'})
x=x.merge(pd.read_csv(base/'contexts.csv'),on=['cell','life'],validate='1:1')
x['diff_from_locked']=x.recheck_gain-x.locked_gain
x['missing']=[(t & ~a).bit_count() for t,a in zip(x.target,x.initial)]
x['extra']=[(a & ~t).bit_count() for t,a in zip(x.target,x.initial)]
x['correct_by_end']=x.recheck_final_mask.eq(x.target)
x['locked_behavior_ok']=x.locked_behavior>=4
x['actions_ok']=x.recheck_behavior>=4
x['retained']=x.recheck_stable.eq(1)
x['close']=x.recheck_closer.eq(1)
x['edit']=x.recheck_edited.eq(1)
x['first_operation']=np.where(x.recheck_first_add>0,'add','drop')
x['edit_context']=np.where(x.altered_at_first_edit==1,'altered','ordinary')
sums=[]; forks=[]; kinds=[]; comparisons=[]; context=[]; pathways=[]
for cell,d in x.groupby('cell'):
    for group,a in d.groupby('cohort'):
        sums.append(dict(cell=cell,cohort=group,n=len(a),full_followup=(a.recheck_npost==128).sum(),
            any_edits=a.edit.sum(),edit_in_window=a.first_edit_in_followup.sum(),
            first_improved=a.close.sum(),any_hit=(a.recheck_hit>0).sum(),retained=a.retained.sum(),
            horizon_exact=a.recheck_end_exact.sum(),life_exact=a.correct_by_end.sum(),
            retained_and_life_exact=(a.retained&a.correct_by_end).sum(),
            L7_only_behavior=(a.actions_ok&~a.locked_behavior_ok).sum(),
            locked_only_behavior=(~a.actions_ok&a.locked_behavior_ok).sum(),
            both_behavior=(a.actions_ok&a.locked_behavior_ok).sum(),
            neither_behavior=(~a.actions_ok&~a.locked_behavior_ok).sum(),
            retained_and_behavior_new=(a.retained&~a.locked_behavior_ok).sum(),
            mean_active=a.recheck_active.mean(),mean_true_altered=a.altered_in_followup.mean(),
            mean_post_delta=(a.recheck_postgain-a.locked_postgain).mean(),
            mean_life_delta=a.diff_from_locked.mean(),contribution_to_all_lives=a.diff_from_locked.sum()/len(d),
            mean_gain_vs_refit=(a.recheck_gain-a.refit_gain).mean(),mean_gain_vs_direct=(a.recheck_gain-a.direct_gain).mean()))
    w=d[d.cohort=='wrong']; r=d[d.cohort=='right']
    for p in ['locked','recheck','refit','direct']:
        comparisons.append(dict(cell=cell,method=p,n=len(d),any_edit=d[p+'_edited'].sum(),
            n_wrong=len(w),natural_repair=w[p+'_stable'].sum(),behavior=(w[p+'_behavior']>=4).sum(),
            n_right=len(r),edit_if_right=r[p+'_edited'].sum(),wrong_by_life_end_if_right=(r[p+'_final_mask']!=r.target).sum(),
            gain=d[p+'_gain'].mean(),L7_minus_method=(d.recheck_gain-d[p+'_gain']).mean(),
            L7_minus_method_if_right=(r.recheck_gain-r[p+'_gain']).mean(),L7_minus_method_if_wrong=(w.recheck_gain-w[p+'_gain']).mean()))
    for (m,q),a in w.groupby(['missing','extra']):
        kinds.append(dict(cell=cell,omitted=m,intrusions=q,n=len(a),first_add=a.recheck_first_add.sum(),
            improved=a.close.sum(),hits=(a.recheck_hit>0).sum(),retained=a.retained.sum(),
            behavior=a.actions_ok.sum(),locked_behavior=a.locked_behavior_ok.sum(),horizon_exact=a.recheck_end_exact.sum()))
    e=d[d.edit]
    for group,a in [('all',e),*e.groupby('cohort'),*e.groupby('first_operation'),*[('regime_'+state,f) for state,f in e.groupby('edit_context')]]:
        m=a[a.matched==1]
        forks.append(dict(cell=cell,subset=group,events=len(a),closer=a.close.sum(),adds=a.recheck_first_add.sum(),
                 during_ordinary=(a.altered_at_first_edit==0).sum(),
                 edited_minus_no_write=a.fork_sham.mean(),benefit=(a.fork_sham>0).sum(),harm=(a.fork_sham<0).sum(),
                 unchanged=(a.fork_sham==0).sum(),matched=len(m),closer_matched=m.close.sum(),
                 redirected_closer=m.redirected_closer.sum(),
                 edited_minus_no_write_matched=m.fork_sham.mean(),redirect_minus_no_write_matched=(m.fork_sham-m.fork_random).mean(),
                 edited_minus_redirect_matched=m.fork_random.mean(),actual_magnitude=m.displacement.mean(),
                 redirect_magnitude=m.other_displacement.mean()))
    for (group,state),a in e.groupby(['cohort','edit_context']):
        context.append(dict(cell=cell,cohort=group,law_at_edit=state,events=len(a),closer=a.close.sum(),
                     adds=a.recheck_first_add.sum(),mean_altered_future=a.altered_in_fork.mean(),
                     mean_vs_no_write=a.fork_sham.mean(),mean_vs_locked_life=a.diff_from_locked.mean(),
                     horizon_correct=a.recheck_end_exact.sum(),life_correct=a.correct_by_end.sum()))
    for group,a in [('all',w),('retained',w[w.retained]),('failed',w[~w.retained])]:
        pathways.append(dict(cell=cell,subset=group,n=len(a),mean_altered=a.altered_in_followup.mean(),
            mean_active=a.recheck_active.mean(),never_edited=(~a.edit).sum(),edited_in_window=a.first_edit_in_followup.sum(),
            first_improved_in_window=(a.close & a.first_edit_in_followup.eq(1)).sum(),
            mean_altered_if_no_window_edit=a.loc[a.first_edit_in_followup.eq(0),'altered_in_followup'].mean(),
            mean_active_if_no_window_edit=a.loc[a.first_edit_in_followup.eq(0),'recheck_active'].mean(),
            first_edit_median_in_window=(a.recheck_first_edit-a.birth)[a.first_edit_in_followup.eq(1)].median(),
            terminal_exact_no_hit=((a.recheck_end_exact==1)&(a.recheck_hit<0)).sum()))
for name,table in [('outcomes',sums),('mistake_types',kinds),('fork_analysis',forks),('alternatives',comparisons),('edit_context',context),('pathways',pathways)]:
    save(name,table)
p=input_csv('probe')
p.cell=p.cell.map({5:'Cstar',6:'T1',7:'T2',8:'T3'})
probes=[]
for (cell,case),g in p.groupby(['cell','case']):
    fixed=g[g.method=='locked'].set_index('life')
    for tag,a in g.groupby('method'):
        a=a.set_index('life')
        probes.append(dict(cell=cell,condition=case,method=tag,n=len(a),hits=(a.hit>0).sum(),
            retained=a.retained.sum(),edited=a.edited.sum(),end_exact=(a.final_mask==a.target).sum(),
            behavior=(a.behavior>=4).sum(),locked_behavior=(fixed.behavior>=4).sum(),
            actions_gained=((a.behavior>=4)&(fixed.behavior<4)).sum(),actions_lost=((a.behavior<4)&(fixed.behavior>=4)).sum(),
            mean_active=a.active.mean(),never_edited=(a.edited==0).sum(),under_8_active=(a.active<8).sum(),
            gain_over_locked=(a.gain-fixed.gain).mean(),gain=a.gain.mean()))
save('probe_analysis',probes)
print('Descriptive files written. No confirmatory changes.')

e=x.loc[x.edit].copy()
e['first_raw_symbol']=e.first_raw_symbol.astype(int)
e['ordinary_when_edited']=e.altered_at_first_edit.eq(0)
e['affected_symbol']=(e.recheck_first_add.eq(e.recheck_closer))
e['started_right']=e.cohort.eq('right')
e['started_wrong']=e.cohort.eq('wrong')
e['harm']=e.fork_sham.lt(0)
e['benefit']=e.fork_sham.gt(0)
cols=dict(n=('life','size'),closer=('recheck_closer','sum'),started_right=('started_right','sum'),
    started_wrong=('started_wrong','sum'),during_ordinary=('ordinary_when_edited','sum'),
    vs_no_write=('fork_sham','mean'),harm=('harm','sum'),benefit=('benefit','sum'),
    mean_screen=('recheck_screen','mean'),mean_validation=('recheck_validation','mean'))
save('first_by_symbol',e.groupby(['cell','first_operation','first_raw_symbol']).agg(**cols).reset_index())
save('first_by_target',e.groupby(['cell','first_operation','affected_symbol']).agg(**cols).reset_index())
