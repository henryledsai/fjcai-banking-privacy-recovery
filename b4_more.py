from b4_master import *
x,su,q,rank,ps,top=[rd(M/(f+'.csv')) for f in 'experiments_360 summary_120 paired_main_180 model_rankings paired_summary_60 target_comparison'.split()]
def ci(r,arr):
 assert len(arr)==2000
 near([r.lower,r.upper],np.quantile(arr,[.025,.975]))
def verify():
 a=rd(H/'ablation_12.csv')
 assert len(a)==12 and not a.duplicated(['model','condition','seed']).any()
 data={f'{r.target}_{r.branch}_{r.model}_{r.condition}_{r.seed}':r for r in pd.concat([a,rd(H/'metrics_36.csv')]).itertuples()}
 a['source']=(H/'ablation_12.csv').as_posix()
 save(A/'monthly_ir_12.csv',a)
 for fn,out,n in [('paired_monthly_ir_12','monthly_ir_pairs_12',12),('paired_ablation_raw_full_6','raw_full_ablation_6',6)]:
  b=rd(H/(fn+'.csv'))
  assert len(b)==n and not b.duplicated(['model','condition','seed']).any()
  for r in b.itertuples():
   for m in ['roc_auc','brier','log_loss','balanced_accuracy','f1']:
    near(getattr(data[r.left],m)-getattr(data[r.right],m),getattr(r,'delta' if m=='roc_auc' else 'delta_'+m))
   boot=rd(H/f'bootstrap/balance_{r.seed}.csv')
   ci(r,boot[r.left+'_auc']-boot[r.right+'_auc'])
  b['source']=(H/(fn+'.csv')).as_posix()
  b['bootstrap_repetitions']=2000
  save(A/(out+'.csv'),b)
 a=a.merge(rd(A/'monthly_ir_pairs_12.csv')[['model','condition','seed','delta']],validate='1:1')
 ab=a.groupby(['model','condition']).agg(without_mean=('roc_auc','mean'),without_sd=('roc_auc','std'),with_minus_without=('delta','mean'),difference_sd=('delta','std'),n_seeds=('seed','size')).reset_index()
 ab['with_mean']=ab.without_mean+ab.with_minus_without
 save(A/'ablation_summary.csv',ab)
 for r in q.query('bootstrap_repetitions==2000').itertuples():
  t=labels[targets.index(r.target)];f=fcodes[families.index(r.family)]
  if f in ['LR','HGB']:
   z=rd(H/f'bootstrap/{t}_{r.seed}.csv')
   def v(c):return z[f'{t}_primary_{f}_{c}_{r.seed}_'+('auc' if t=='balance' else 'f1')]
   ci(r,v('full')-v('raw'))
  else:ci(r,rd((V if r.recovery_pair else U)/f'bootstrap/{f}_{r.pooling.lower()}_{t}_{r.seed}.csv')[r.primary_metric])
 sp=rd(Z/'split_indices.csv')
 ts={s:set(sp.query('seed==@s and partition=="test"').row_index) for s in seeds}
 assert all(len(z)==16000 for z in ts.values())
 save(S/'seed_overlap.csv',[dict(seed_a=i,seed_b=j,test_n=16000,shared=len(ts[i]&ts[j]),fraction=len(ts[i]&ts[j])/16000) for i,j in itertools.combinations(seeds,2)])
 parts=[]
 for i,d in [(3,H),(4,W)]:
  a=rd(d/'per_class_metrics.csv')
  if i==3:a=a.query('branch=="primary"')
  for r in a.itertuples():
   t,f,p,fam,m=who(i,r)
   if t in targets[3:5]:parts.append(dict(target=t,method=m,condition=r.condition.title(),seed=r.seed,**{k:getattr(r,k) for k in 'code label precision recall f1 support predicted auc_ovr predicted_share'.split()}))
 pc=pd.DataFrame(parts)
 assert len(pc)==840 and not pc.duplicated(K+['code']).any()
 ck=pc.groupby(K).f1.mean()
 near(ck,x.set_index(K).loc[ck.index,'score'])
 save(S/'per_class.csv',pc.groupby(['target','method','condition','code','label']).mean(numeric_only=True).drop(columns='seed').reset_index())
 save(S/'cost.csv',rd(U/'computational_cost.csv').groupby('family').agg(forward_s=('forward_s','sum'),representations=('representation','size'),peak_ram_mib=('peak_ram_mib','max'),reserved_mib=('reserved_mib','max')).reset_index())
 save(S/'churn_input.csv',rd(Z/'metrics.csv').query('task=="churn" and condition in ["raw","full"]'))
 print(ab,pc.groupby('target').size())
if __name__=='__main__':verify()
