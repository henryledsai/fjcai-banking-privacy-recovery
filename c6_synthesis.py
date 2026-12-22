from c6_sources import *
def build():
 def move(p,f,d):save(D/(d+'.csv'),get(p,f))
 for p,fs in [(C,'privacy_utility_6 privacy_utility_summary component_summary representation_mapping'),(Q,'summary feature_groups token_linkability_summary'),(O,'privacy_utility_summary feature_release_matrix interaction_summary'),(U,'bootstrap_intervals fold_summary transitions_mean cost_summary mean_metrics'),(V,'primary direct_balance proxy_summary distance lineage class_summary bootstrap_intervals')]:
  for f in fs.split():move(p,f,{C:'c1_2',Q:'c3',O:'c4',U:'c52',V:'c53'}[p]+'_'+f)
 for f in ['cost','method_contrasts','bootstrap_protocols','per_class','seed_overlap']:save(D/('b4_'+f+'.csv'),rd(B/'statistics'/(f+'.csv')))
 save(D/'ablation_summary.csv',rd(B/'ablation/ablation_summary.csv'))
 b=table('v1_360');q=table('summary_120')
 extra=b.groupby(['target','method','condition'],as_index=False)[['accuracy','balanced_accuracy','brier','log_loss','ap','macro_f1','auc_ovr_macro','missing_predictions']].mean()
 save(D/'secondary.csv',extra)
 assert len(get(C,'conditions_108'))==108
 for p in [Q,O]:
  for r in get(p,'summary').itertuples():
   z=get(p,'validation_metrics' if p==Q else 'validation_metrics_48')
   v=z[(z.task==r.task)&(z.model==r.model)&(z.config==r.config)].roc_auc
   near([r.roc_auc_mean,r.roc_auc_std],[v.mean(),v.std()])
 for r in get(C,'privacy_utility_6').itertuples():
  d=table('reconstruction_108');z=d[(d.model==r.model)&(d.seed==r.seed)]
  for t,k in [('geography','privacy'),('churn','utility')]:
   v=z[z.task==t].set_index('condition').roc_auc
   near([v.raw,v.full,v.full-v.raw],[getattr(r,f'{a}_auc_{k}') for a in ['raw','full','delta']])
 u=get(U,'metrics_120');keys=['repeat','fold','task','model']
 wide=u.pivot(index=keys,columns='pipeline',values='outer_A_roc_auc')
 folds=get(U,'fold_summary').set_index(keys).sort_index()
 near(wide,folds[['V1','V2']]);near(wide.V2-wide.V1,folds.delta)
 ge=folds.reset_index().query("task=='geography'");assert len(ge)==30 and (ge.delta<0).all()
 pareto=[]
 for m,g in ge.groupby('model'):
  assert ((g.churn>=0)==(g.pareto=='V2')).all()
  pareto.append(dict(model=m,favorable=int((g.churn>=0).sum()),tradeoff=int((g.churn<0).sum()),n=len(g)))
 save(D/'pareto.csv',pareto)
 for row in get(U,'bootstrap_intervals').query("metric=='auc'").itertuples():
  f=folds.reset_index();f=f[(f.task==row.task)&(f.model==row.model)]
  near([row.V1,row.V2,row.delta],f[['V1','V2','delta']].mean())
 tr=get(U,'decision_transitions').query("part=='outer'")
 assert (tr.changed==tr.up+tr.down).all() and (tr.changed==tr.correct_to_wrong+tr.wrong_to_correct).all()
 assert (tr.correct_to_wrong-tr.wrong_to_correct==tr.delta_fn+tr.delta_fp).all()
 for r in get(U,'cost_summary').itertuples():
  z=tr[(tr.model==r.model)&(tr.task=='churn')&(tr.policy==r.policy)]
  cost=z.delta_fp+r.ratio*z.delta_fn
  near([r.delta,r.delta_1000,r.reduced],[cost.sum()/3,cost.mean()*1000/8202,(cost<0).sum()])
 v=get(V,'fold_metrics').query("part=='outer'")
 for r in get(V,'primary').itertuples():
  z=v[(v.task==r.task)&(v.method==r.method)]
  near(z.primary,z[r.metric]);near([z.primary.mean(),z.primary.std(),z.primary.median(),z.primary.min(),z.primary.max()],[r.mean,r.std,r.median,r.min,r.max])
  if r.method in ('LR','HGB') and r.task=='geography':near(z.sort_values(['repeat','fold']).primary,ge[ge.model==r.method].sort_values(['repeat','fold']).V2)
 save(D/'residual_secondary.csv',v.groupby(['task','method'],as_index=False)[['accuracy','balanced_accuracy','ap','macro_auc_ovr','brier','ece','majority_share','predicted_classes','log_loss']].mean())
 direct=get(V,'direct_balance')
 near(1-(direct.n_up+direct.n_down)/8202,direct.retained)
 for c in get(V,'bootstrap_intervals').query("task=='direct'").itertuples():np.testing.assert_allclose(c.mean,direct[c.metric].mean(),rtol=1e-15,atol=1e-12)
 a=get(V,'comparability')
 a['split_index_sha256']=sha(sp);a['fold_index']='fold_fingerprints.csv'
 a['historical_population']='80000, test 16000 per seed';a['current_population']='41010, outer 8202 x 15'
 a['threshold']=np.where(a.metric=='roc_auc','validation BA, AUC threshold-free','argmax, lowest code on tie')
 a['historical_bootstrap']='paired class-stratified by seed'
 a['comparison']='Descriptively comparable with limitations'
 a['contrast']='B4 Full vs C5.3';a['reason']='Different sample, split and release schema'
 a['current_score']=[v[(v.task==r.task)&(v.method==r.model)].primary.mean() for r in a.itertuples()]
 a['selected_stage']='C5.3';a.loc[a.task=='geography','selected_stage']='C5.2 reused'
 a['old_source']='B4'
 rows=[a]
 for phase in ['C4','C5.2']:
  for m in ['LR','HGB']:
   x=a[(a.model==m)&(a.task=='geography')].copy()
   x['contrast']=phase+' V1 vs A';x['comparison']='Directly comparable'
   x['reason']='Within phase only, common rows, models and procedures';x['old_source']=phase;x['selected_stage']=phase
   if phase=='C4':
    x['historical']=x['current_split']='48k train,16k validation, seeds 42..44'
    x['historical_population']=x['current_population']='80000, 16000 validation per seed'
    x['fold_index']='historical split only';x['old_bootstrap']=0;x['current_bootstrap']=x['historical_bootstrap']='none'
    g=get(O,'privacy_utility_summary');v1=g[g.model==m].set_index('config').privacy_mean
    x['historical_score']=v1.Full;x['current_score']=v1.V2
   else:
    x['historical']=x.current_split;x['historical_population']=x.current_population;x['old_bootstrap']=2000;x['historical_bootstrap']=x.current_bootstrap
    x['historical_score']=ge[ge.model==m].V1.mean()
   rows.append(x)
 z=a[a.task!='geography'].copy()
 z['historical_schema']='V1 Full 26';z['historical_score']=np.nan;z['old_bootstrap']=np.nan
 z['historical_population']=z['historical']=z['historical_bootstrap']='No V1 attack on matching folds'
 z['old_source']='V1 release';z['comparison']='Not directly comparable';z['contrast']='V1 release vs C5.3 controlled';z['reason']='V1 directly exposes value or perturbed source. No matched attack'
 rows.append(z)
 save(D/'comparability.csv',pd.concat(rows).drop(columns=['C4','C52','paired_B4_current','paired_C52_V1_V2']))
 print('checks OK',direct[['retained','mean_relative']].mean(),len(a))
if __name__=='__main__':build()
