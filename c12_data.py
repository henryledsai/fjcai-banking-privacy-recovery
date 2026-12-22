from c12_check import *
m=rd(D/'conditions_108.csv');checks=js(A/'checks.json')
metrics='roc_auc ap pr_auc brier log_loss threshold accuracy precision recall f1 balanced_accuracy tn fp fn tp predicted_positive_rate'.split()
ctr=[('identifier-deletion','raw'),('token-only','raw'),('noise-only','raw'),('full','raw'),('full','noise-only'),('full','token-only'),('hash-only','raw'),('full','no-hash')]
names=['Delete − Raw','Token − Raw','Noise − Raw','Full − Raw','Full − Noise','Full − Token','Hash − Raw','Full − No-hash']
def agg(tab,by,fields):
 a=tab.groupby(by,sort=False)[fields].agg(['mean','std']);a.columns=['_'.join(i) for i in a.columns]
 return a.reset_index()
def calc():
 small=m[m.condition.isin(['raw','full'])]
 assert len(small)==24
 x=rd(B/'master/experiments_360.csv');q=rd(B/'master/paired_main_180.csv');ci=rd(Z/'paired_auc_intervals.csv')
 assert len(x)==360 and len(q)==180 and len(ci)==6
 b4=rd(B/'statistics/churn_input.csv')
 pd.testing.assert_frame_equal(b4,small.query('task=="churn"')[b4.columns].reset_index(drop=True),check_exact=True)
 modelmap=dict(LR='Logistic Regression',HGB='HistGradientBoosting')
 for r in small.query('task=="geography"').itertuples():
  z=x[(x.target=='Geographic')&(x.method==modelmap[r.model])&(x.condition==r.condition.title())&(x.seed==r.seed)]
  assert len(z)==1
  for k in metrics:near(z[k].item(),getattr(r,k))
 rows=[];inter=[];pair=[]
 for ks,g in m.groupby(key,sort=False):
  rec=dict(zip(key,ks));z=g.set_index('condition')
  for j,(a,b) in enumerate(ctr):
   rows.append(dict(rec,contrast=j+1,left=a,right=b,**{'delta_'+k:z.at[a,k]-z.at[b,k] for k in metrics}))
  inter.append(dict(rec,**{k:(z.at['full',k]-z.at['noise-only',k])-(z.at['token-only',k]-z.at['raw',k]) for k in metrics}))
  e=rec.copy()
  for k in metrics+['source_line','validation_max_ba','validation_tied_cutoffs']:
   for c in ['raw','full']:e[c+'_'+k]=z.at[c,k]
   if k in metrics:e['delta_'+k]=e['full_'+k]-e['raw_'+k]
  pair.append(e)
 a=pd.DataFrame(rows);u=pd.DataFrame(inter);p=pd.DataFrame(pair)
 assert len(a)==96 and len(u)==12 and a.query('contrast>=7').filter(like='delta_').eq(0).all().all()
 save(D/'component_contrasts.csv',a);save(D/'interaction.csv',u)
 save(D/'component_summary.csv',agg(a,['task','model','contrast','left','right'],['delta_'+k for k in metrics]))
 save(D/'condition_summary.csv',agg(m,['task','model','condition'],metrics))
 save(D/'interaction_summary.csv',agg(u,['task','model'],metrics))
 for t,out in zip(tasks,['geographic','churn']):save(D/(out+'_comparison.csv'),p[p.task==t])
 for name,fields in [('threshold','threshold validation_max_ba validation_tied_cutoffs balanced_accuracy recall precision f1 predicted_positive_rate roc_auc'),('error','tn fp fn tp accuracy predicted_positive_rate')]:
  save(D/(name+'_analysis.csv'),p[key+[c for c in p if any(c==s+'_'+f for f in fields.split() for s in ['raw','full','delta'])]])
 pu=[]
 for (model,s),g in p.groupby(['model','seed'],sort=False):
  z=g.set_index('task');e=dict(model=model,seed=s)
  for t,label in zip(tasks,['privacy','utility']):
   for c in ['raw','full','delta']:e[c+'_auc_'+label]=z.at[t,c+'_roc_auc']
  old=ci[(ci.model==model)&(ci.seed==s)].iloc[0]
  qq=q[(q.target=='Geographic')&(q.method==modelmap[model])&(q.seed==s)]
  assert len(qq)==1
  near([old.delta_auc,old.lower_95,old.upper_95],qq[['delta','lower','upper']].values[0]);near(old.delta_auc,e['delta_auc_privacy'])
  pu.append(dict(e,privacy_lower_95=old.lower_95,privacy_upper_95=old.upper_95))
 pu=pd.DataFrame(pu);save(D/'privacy_utility_6.csv',pu)
 save(D/'privacy_utility_summary.csv',agg(pu,['model'],list(pu.columns[2:8])))
 save(D/'metric_summary.csv',agg(p,['task','model'],[s+'_'+k for k in metrics for s in ['raw','full','delta']]))
 bal=q.query('target=="Balance Group" and method_type=="Frozen"')
 sen=[]
 for scope,v,n in [('all',bal,8),('without_ViDeBERTa',bal[bal.family!='ViDeBERTa'],6),('ViDeBERTa_only',bal[bal.family=='ViDeBERTa'],2)]:
  assert len(v)==3*n and v.method.nunique()==n
  near(v.Full-v.Raw,v.delta)
  sen.append(dict(scope=scope,methods=n,pairs=len(v),mean_raw=v.Raw.mean(),mean_full=v.Full.mean(),mean_delta=v.delta.mean(),**{'seed_'+str(s):v[v.seed==s].delta.mean() for s in seeds}))
 save(D/'sensitivity_videberta.csv',sen)
 save(D/'residual_context.csv',x.query('method_type=="Tabular" and condition=="Full"').groupby(['target','method','primary_metric','feature_schema']).score.agg(['mean','std']).reset_index())
 pc=rd(B/'statistics/per_class.csv');marr=pc[(pc.target=='Encoded Marital Status')&(~pc.method.isin(modelmap.values()))]
 save(D/'married_check.csv',marr.groupby('code')[['support','recall','predicted_share']].mean().reset_index())
 ir=rd(B/'ablation/monthly_ir_pairs_12.csv');abl=rd(B/'ablation/monthly_ir_12.csv')
 assert len(ir)==len(abl)==12 and ir.lower.gt(0).all()
 for r in ir.itertuples():
  e=abl[(abl.model==r.model)&(abl.seed==r.seed)&(abl.condition==r.condition)]
  z=x[(x.method==modelmap[r.model])&(x.target=='Balance Group')&(x.seed==r.seed)&(x.condition==r.condition.title())]
  near(z.score.item()-e.roc_auc.item(),r.delta)
 save(D/'monthly_ir_context.csv',abl.groupby(['model','condition']).roc_auc.mean().reset_index().merge(ir.groupby(['model','condition']).delta.mean().reset_index()))
 for name,f in [('privacy_utility',pu),('component_analysis',a)]:dump(J/(name+'.json'),f.to_dict('records'))
 dump(J/'metadata.json',dict(version='1.0.0',source='final_reconstruction V2',seeds=seeds,n_test_per_seed=16000,privacy='Geographic ROC-AUC',utility='Retrospective churn ROC-AUC',privacy_utility='6 model x seed points. Delta = Full minus Raw. Historical 95% paired intervals for geography only, 200 repetitions.',component_analysis='96 task x model x seed x contrast rows. Delta = left minus right. FP FN TP TN use counts. AP is average precision. PR AUC uses trapezoids.',threshold='Locked on validation for each canonical fit',units='Scores in [0,1] except log loss. Deltas signed. No aggregate privacy index.'))
 print(pu.round(9).to_string(index=False));print(pd.DataFrame(sen).to_string(index=False))
if __name__=='__main__':calc()
