from c3_results import *
from sklearn.metrics import roc_auc_score
v=data('validation_metrics').query('config=="Full"')
age=rd(T/'validation_thresholds.csv').query('target=="age_ge50" and model=="HGB" and condition=="full"')
old=rd(T/'validation_probabilities.csv.gz').query('target=="age_ge50" and model=="HGB" and condition=="full"')
orig=rd(Z/'validation_probabilities.csv.gz').query('fit_condition=="full"')
rows=[]
with threadpool_limits(limits=1):
 for s in seeds:
  d,tr,va=inputs(s);x=full(d,tr,va,s,'age');ys=labels(d,tr,s)
  for r in v[(v.seed==s)&(v.task!='balance')].itertuples():
   t=r.task;b=old[old.seed==s] if t=='age' else orig[(orig.seed==s)&(orig.task==t)&(orig.model==r.model)]
   np.testing.assert_array_equal(b.row_index,va);np.testing.assert_array_equal(b.label,ys[t].loc[va])
   diff=None
   if t=='age':
    rec=age[age.seed==s].iloc[0]
    assert sha(T/rec.file)==rec.sha256
    p=joblib.load(T/rec.file).predict_proba(x.loc[va])[:,1]
    diff=np.max(abs(p-b.probability.to_numpy()));assert diff>1e-12
   auc=roc_auc_score(b.label,b.probability)
   rows.append(dict(task=t,model=r.model,seed=s,historical_validation_auc=auc,c3_validation_auc=r.roc_auc,auc_difference=r.roc_auc-auc,threshold_difference=r.threshold-b.threshold.iloc[0],prior_model_on_c3_max_probability_difference=diff))
save(A/'baseline_alignment.csv',rows)
print(pd.DataFrame(rows).groupby('task')[['auc_difference','threshold_difference','prior_model_on_c3_max_probability_difference']].agg(['min','max']).to_string())
