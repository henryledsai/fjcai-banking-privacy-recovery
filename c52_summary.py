from c52_metrics import *
def summarize():
 a=table('paired_comparisons_60')[keys+['V1','V2','delta']]
 b=table('bootstrap_intervals')
 gr=['model','task']
 z=a.pivot(index=['repeat','fold','model'],columns='task',values='delta').reset_index()
 z['pareto']=np.select([(z.geography<=0)&(z.churn>=0)&(z.geography<z.churn),(z.geography>=0)&(z.churn<=0)&(z.geography>z.churn)],['V2','V1'],'tradeoff_or_tie')
 save(out/'fold_summary.csv',a.merge(z,on=['repeat','fold','model']))
 r=a.groupby(['repeat']+gr)[['V1','V2','delta']].mean().reset_index()
 save(out/'repetition_summary.csv',r)
 stats=[]
 for unit,df in [('fold',a),('repeat',r)]:
  for (m,t),u in df.groupby(gr):
   w=b[(b.model==m)&(b.task==t)&(b.metric=='auc')].iloc[0]
   for col in ['V1','V2','delta']:
    v=u[col];near(v.mean(),w[col])
    stats.append(dict(unit=unit,model=m,task=t,metric=col,mean=v.mean(),sd=v.std(),median=v.median(),minimum=v.min(),maximum=v.max(),negative=(v<0).sum(),positive=(v>0).sum(),same_direction=(v*v.mean()>0).sum()))
 save(out/'stability.csv',stats)
 x=table('decision_transitions')
 x=x[x.part=='outer'].drop(columns='part')
 g=['model','task','policy']
 cnt=x.groupby(g+['repeat']).sum(numeric_only=True).drop(columns='fold')
 save(out/'transitions_by_repeat.csv',cnt.reset_index())
 avg=cnt.groupby(g).mean()
 for f in ['delta_fp','delta_fn']:
  u=avg[f].unstack();near(u.A,u.B+u.threshold_only)
 save(out/'transitions_mean.csv',avg.reset_index())
 save(out/'transitions_per_1000.csv',(avg*1000/41010).reset_index())
 l=table('metrics_long');l=l[l.part=='outer']
 save(out/'mean_metrics.csv',l.groupby(g+['pipeline']).mean(numeric_only=True).drop(columns=['repeat','fold']).reset_index())
 costs=[];summary=[]
 for (m,q),d in l[l.task=='churn'].groupby(['model','policy']):
  one,two=[d[d.pipeline==v].set_index(['repeat','fold']).sort_index() for v in schemas]
  assert len(one)==len(two)==15 and one.index.equals(two.index)
  diff=two[['fp','fn']]-one[['fp','fn']]
  pd.testing.assert_frame_equal(diff,x[(x.model==m)&(x.task=='churn')&(x.policy==q)].set_index(['repeat','fold'])[['delta_fp','delta_fn']].rename(columns=lambda k:k[6:]),check_dtype=False)
  def br(f,n):return -f/n if n and f*n<0 else 'all' if not f and not n else 'none'
  for ratio in ratios:
   v1,v2=[v.fp+ratio*v.fn for v in [one,two]]
   dc=v2-v1
   near(dc,diff.fp+ratio*diff.fn)
   tags=dict(model=m,policy=q,ratio=ratio)
   for k in one.index:
    f,n=diff.loc[k]
    costs.append(dict(**tags,repeat=k[0],fold=k[1],V1=v1[k],V2=v2[k],delta=dc[k],V1_1000=v1[k]*1000/8202,V2_1000=v2[k]*1000/8202,delta_1000=dc[k]*1000/8202,break_even=br(f,n)))
   w=b[(b.model==m)&(b.policy==q)&(b.ratio==ratio)].iloc[0]
   for v,c in zip([v1,v2,dc],['V1','V2','delta']):near(v.mean()*1000/8202,w[c])
   summary.append(dict(**tags,V1=v1.sum()/3,V2=v2.sum()/3,delta=dc.sum()/3,V1_1000=w.V1,V2_1000=w.V2,delta_1000=w.delta,lo=w.delta_lo,hi=w.delta_hi,reduced=(dc<0).sum(),fraction=(dc<0).mean(),break_even=br(diff.fp.sum(),diff.fn.sum())))
 save(out/'operational_cost.csv',costs);save(out/'cost_summary.csv',summary)
 print(b.head(4).to_string(index=False));print(z.groupby(['model','pareto']).size());print(avg.iloc[:,-7:])
if __name__=='__main__':summarize()
