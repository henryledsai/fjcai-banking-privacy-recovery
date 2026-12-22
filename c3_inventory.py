from c3_run import *
from sklearn.metrics import roc_auc_score
def rates(tx,vx,ty,vy):
 lookup=pd.Series(ty,index=tx).groupby(level=0).mean()
 pred=pd.Series(vx).map(lookup);ok=pred.notna().values
 return dict(covered=int(ok.sum()),coverage=ok.mean(),correct=int(((pred.values[ok]>.5)==vy[ok]).sum()),conditional_accuracy=((pred.values[ok]>.5)==vy[ok]).mean())
def inventory():
 base=rd(R/'multi_attribute_b1_1/feature_lineage.csv').set_index('field')
 prior=rd(R/'multi_attribute_b1_1/categorical_encoder_audit.csv')
 inv=[];link=[];tem=[];line=[];over=[];sets={}
 for k,v in deps.items():
  for f in v:line.append(dict(source=f,destination=k,operation=base.loc[k,'source'],evidence='protocol.release_features'))
 for f,label in [('origin_province','Geographic'),('exit','Churn'),('age','Age Group'),('gender','Gender'),('balance','Balance Group'),('married','Encoded Marital Status'),('occupation','Occupation')]:
  line.append(dict(source=f,destination=label,operation='target',evidence='B4 and C1 definitions'))
 for s in seeds:
  d,tr,va=inputs(s);sets[s]=[set(tr),set(va)];a=full(d,tr,va,s,'geography');x=d.loc[tr].copy()
  for k in deps:
   if k=='balance_income_ratio':x[k]=x.balance/(x.monthly_ir+1)
   if k=='customer_value_score':x[k]=.4*x.engagement_score+.4*x.credit_sco+.2*x.tenure_ye
   if k=='risk_credit_ratio':x[k]=x.risk_score/(x.credit_sco+1)
  for c in x:
   inv.append(dict(seed=s,field=c,raw_dtype=str(x[c].dtype),missing=x[c].isna().sum(),cardinality=x[c].nunique(),full_cardinality=a.loc[tr,c].nunique() if c in a else None,full_dtype=str(a[c].dtype) if c in a else None))
  for c in ['full_name','address']:
   b=a.loc[tr,c];v=a.loc[va,c];count=b.value_counts();ok=v.isin(count.index)
   ty=d.loc[tr,'gender'].eq('female').astype(int).to_numpy() if c=='full_name' else d.loc[tr,'origin_province'].eq(pr.HCMC).astype(int).to_numpy()
   vy=d.loc[va,'gender'].eq('female').astype(int).to_numpy() if c=='full_name' else d.loc[va,'origin_province'].eq(pr.HCMC).astype(int).to_numpy()
   assert len(set(ty))==2
   row=dict(seed=s,field=c,target='gender_female' if c=='full_name' else 'geography',train_unique=len(count),validation_unique=v.nunique(),validation_seen_unique=v[ok].nunique(),validation_unseen_unique=v[~ok].nunique(),val_unique_seen_rate=v[ok].nunique()/v.nunique(),val_unique_unseen_rate=v[~ok].nunique()/v.nunique(),train_repeated_key_rate=(count>1).mean(),train_repeated_row_rate=b.duplicated(keep=False).mean(),validation_repeated_row_rate=v.duplicated(keep=False).mean(),seen_rows=ok.sum(),unseen_rows=(~ok).sum(),seen_rate=ok.mean(),unseen_rate=(~ok).mean(),equality_preserved=True,train_keys_below20=(count<20).sum(),seen_rare_rows=(v.map(count)<20).sum())
   raw=rates(b.to_numpy(),v.to_numpy(),ty,vy)
   assert raw==rates(d.loc[tr,c].to_numpy(),d.loc[va,c].to_numpy(),ty,vy)
   link.append(dict(row,encoding='token',**raw,train_encoded_keys=b.nunique()))
   for l in models:
    enc=ev.make_model(a[[c]],l,s)[0].transformers[1][1][-1]
    enc.fit(b.to_frame())
    def transform(vals):
     o=enc.transform(vals.to_frame())
     return np.asarray(o.argmax(axis=1)).ravel() if l=='LR' else o.ravel()
    tx,vx=transform(b),transform(v)
    if c=='full_name':
     r=prior[(prior.seed==s)&(prior.condition=='full')&(prior.learner==l)].iloc[0]
     assert raw['covered']==r.lookup_covered and raw['correct']==r.lookup_covered and r.train_names==len(count)
    link.append(dict(row,encoding=l,train_encoded_keys=len(np.unique(tx)),**rates(tx,vx,ty,vy)))
  created=pd.to_datetime(x.created_date,format='%d/%m/%Y');last=pd.to_datetime(x.last_active_date,format='%d/%m/%Y')
  for c in ['created_date','last_active_date','last_transaction_month','active_member','tenure_ye','engagement_score']:
   vals=a.loc[tr,c]
   tem.append(dict(seed=s,field=c,train_unique=vals.nunique(),last_before_creation=int((last<created).sum()),signed_order_auc_exit=roc_auc_score(x.exit.astype(int),vals.astype(float)),n=48000))
 for i,j in itertools.combinations(seeds,2):
  for u,v in itertools.product(range(2),repeat=2):over.append(dict(seed1=i,seed2=j,part1=['train','validation'][u],part2=['train','validation'][v],shared=len(sets[i][u]&sets[j][v])))
 save(D/'token_linkability_summary.csv',link);save(D/'temporal_checks.csv',tem);save(D/'feature_train_stats.csv',inv);save(D/'feature_lineage.csv',line);save(A/'overlap.csv',over)
 print(pd.DataFrame(link)[['seed','field','encoding','train_unique','train_encoded_keys','covered','conditional_accuracy']].to_string(index=False))
if __name__=='__main__':inventory()
