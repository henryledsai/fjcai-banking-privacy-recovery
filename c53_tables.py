from c53_eval import *
def summary():
 v=get53('fold_metrics');c=get53('class_metrics')
 key=['repeat','fold','task','method']
 assert not v.duplicated(key+['part']).any() and len(v)==900
 v=v[v.part=='outer'].drop(columns=['part','majority_id'])
 c=c[c.part=='outer']
 save(data/'class_summary.csv',c.groupby(['task','method','class_id','label'])[['support','predicted','share','precision','recall','f1','auc']].mean().reset_index())
 a=v.melt(id_vars=key,var_name='metric').dropna()
 d=get53('direct_balance').assign(task='direct',method='A').melt(id_vars=key,var_name='metric')
 classes=c[c.task.isin(['occupation','married'])].melt(id_vars=key+['class_id'],value_vars=['precision','recall','f1'],var_name='metric')
 classes['metric']=classes.metric+'_'+classes.class_id.astype(str)
 a=pd.concat([a,d,classes.drop(columns='class_id')],ignore_index=True)
 sub=a[a.metric.isin(['roc_auc','macro_f1'])].pivot(index=['task','repeat','fold','metric'],columns='method',values='value').reset_index()
 delta=[]
 for m,b in itertools.product(models,bases):
  delta.append(sub[['repeat','fold','task','metric']].assign(value=sub[m]-sub[b],method=m,reference=b))
 delta=pd.concat(delta)
 save(data/'baseline_deltas.csv',delta)
 a=pd.concat([a.assign(reference='none'),delta])
 g=['task','method','metric','reference']
 r=a.groupby(g+['repeat']).value.mean().reset_index()
 save(data/'repetition_summary.csv',r)
 def describe(v):return v.groupby(g).value.agg(['mean','std','median','min','max','count']).reset_index()
 summary=describe(a);assert summary['count'].eq(15).all()
 save(data/'fold_statistics.csv',summary);save(data/'repeat_statistics.csv',describe(r))
 ci=rd(audit/'ci_raw.csv')
 if (audit/'extra.csv').exists():ci=pd.concat([ci,rd(audit/'extra.csv')])
 result=ci.merge(summary,on=g,validate='1:1',how='left')
 assert not result.isna().any().any() and result.valid.eq(2000).all()
 save(data/'bootstrap_intervals.csv',result)
 perf=result[result.metric.isin(['roc_auc','macro_f1'])&(result.reference=='none')]
 save(data/'primary.csv',perf)
 for m in models:
  z=rd(out/'bootstrap_intervals.csv').query("model==@m and task=='geography'").iloc[0]
  q=perf.query("task=='geography' and method==@m").iloc[0]
  near(q[['mean','lo','hi']].to_numpy(float),[z.V2,z.V2_lo,z.V2_hi])
 p=get53('proxy').groupby(['task','fields']).sum(numeric_only=True).reset_index()
 p['coverage']=p.matched/123030;p['matched_accuracy']=p.correct/p.matched;p['pure_precision']=p.pure_correct/p.pure_matched
 save(data/'proxy_summary.csv',p.drop(columns=['repeat','fold']))
 lines=[]
 for f in allow:
  lines.append(dict(field=f,sources='|'.join(deps.get(f,[f])),transform='derived' if f in deps else 'epoch_days' if f in pr.DATES else 'Gaussian 0.01' if f in pr.NOISE else 'unchanged',provenance='unknown' if f in policy.UNKNOWN else 'known computation' if f in deps else 'CSV source',controlled_18=f in small,V2_20=True))
 save(data/'lineage.csv',lines)
 b4=rd(B/'master/experiments_360.csv');b4=b4[(b4.method_type=='Tabular')&(b4.condition=='Full')]
 c4=rd(D4/'validation_metrics_48.csv')
 names=['Occupation','Encoded Marital Status','Balance Group','Gender','Age Group','Geographic']
 rows=[]
 for t,n in zip(K53,names):
  b=b4[b4.target==n];assert len(b)==6
  for m in models:
   u=b[b.method.str.contains('Logistic' if m=='LR' else 'Hist')]
   assert len(u)==3
   rows.append(dict(task=t,model=m,dataset=sha(pr.DATASET),historical='B4 Full test 48/16/16k seeds 42..44',historical_schema=b.feature_schema.iloc[0],historical_score=u.score.mean(),target='raw >= median(train)' if t=='balance' else b.target_definition.iloc[0],metric=b.primary_metric.iloc[0],old_bootstrap=int(b.bootstrap_repetitions.iloc[0]),C4='validation 16k only' if t=='geography' else 'absent',C52='26 vs 20 paired' if t=='geography' else 'absent',current_split='C5.2 24606/8202/8202 x15',current_fields=len(schema(t)),current_bootstrap='2000 shared row weights',paired_B4_current=False,paired_C52_V1_V2=t=='geography'))
 save(data/'comparability.csv',rows)
 print(c4[c4.task=='geography'].groupby(['model','config']).roc_auc.mean())
 print(perf[perf.method.isin(models)].round(6).to_string(index=False))
if __name__=='__main__':summary()
