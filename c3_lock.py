from c12_check import P,R,Z,B,C,read,rd,sha,dump,save,js,near,pr,pd,np,paper,itertools,seeds,models
import datetime,shutil,sklearn
from datetime import timezone
Q=R/'privacy_diagnostics_c3';D=Q/'data';A=Q/'audit';L=Q/'reports';F=Q/'figures'
T=R/'multi_attribute_b2_official';V=R/'extended_attribute_b3_2';U=R/'extended_attribute_b3_3_official';S=Z/'split_indices.csv'
doc=P('C3_DIAGNOSTIC_PROTOCOL.md')
def now():return datetime.datetime.now(timezone.utc).isoformat()
groups={f'G{i}':v.split() for i,v in enumerate(['full_name address','age gender married occupation','balance monthly_ir','credit_sco risk_score','created_date last_active_date last_transaction_month','nums_card nums_service active_member tenure_ye'],1)}
deps={'balance_income_ratio':['balance','monthly_ir'],'customer_value_score':['engagement_score','credit_sco','tenure_ye'],'risk_credit_ratio':['risk_score','credit_sco']}
def fields(cols,g):
 drop=set(groups.get(g,[]));drop.update(k for k,v in deps.items() if drop.intersection(v))
 return [k for k in cols if k not in drop]
primary=['geography','churn'];tasks=primary+['age','balance']
def lock():
 assert not Q.exists()
 assert sha(pr.DATASET)==pr.DATA_SHA256 and sha(S)=='65ad70554acf6d4cc88ffc970debf62f47c09ffc3f3b1abf10c12931835db2ab'
 assert sha(U/'locked_protocol.json')==read(U/'locked_protocol.sha256').strip()
 b=js(U/'locked_protocol.json')['settings']
 for f in ['protocol.py','evaluation.py']:assert sha(f)==js(V/'locked_protocol.json')['hashes'][f]
 schemas=rd(B/'master/schemas.csv')
 main=rd(C/'data/representation_mapping.csv').query('condition=="full"').schema.item().split('|')
 sc=dict(geography=main,churn=main,age=js(T/'locked.json')['config']['fields'],balance=b['features']['balance_primary'])
 for k,t in [('geography','Geographic'),('age','Age Group'),('balance','Balance Group')]:assert sc[k]==schemas[schemas.target==t].field.tolist()
 assert fields(sc['balance'],'G3')==b['features']['balance_ablation']
 assert all(len(sc[k])==n for k,n in zip(tasks,[26,26,14,12]))
 conf=[]
 for t in tasks:
  for s,l,g in itertools.product(seeds,models if t in primary else ['HGB'],['Full',*groups]):
   f=fields(sc[t],g)
   if g!='Full' and f==sc[t]:continue
   conf.append(dict(task=t,model=l,seed=s,config=g,n_fields=len(f),fields='|'.join(f),removed='|'.join(k for k in sc[t] if k not in f)))
 assert len(conf)==126
 for d in [A,L,D,F/'png',F/'svg']:d.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(doc,Q/doc.name)
 paths=[pr.DATASET,S,doc,paper,*map(P,['AGENTS.md','PROJECT_SCOPE.md','THESIS_ROADMAP.md','README.md','RECOVERY.md','MULTI_ATTRIBUTE_PROXY_AUDIT.md','EXTENDED_ATTRIBUTE_LEAKAGE_AUDIT.md','MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md','protocol.py','evaluation.py','main.py','pilot_b32.py','multi_b2.py','c3_lock.py','c12_check.py']),*P('.').glob('*PROTOCOL*.md'),R/'reconstruction_check_080615/paper_audit/reconstruction_protocol.md',R/'multi_attribute_b1_1/categorical_encoder_audit.csv',R/'multi_attribute_b1_1/feature_lineage.csv']
 for d in [B,C]:paths.extend(p for p in d.rglob('*') if p.is_file())
 for d in [T,U,V]:paths.extend(p for p in d.glob('*') if p.is_file() and ('test' not in p.name))
 for k,v in b['records'].items():
  if k.startswith('balance_') and '_HGB_full_' in k:paths.extend([V/v['path'],V/v['pipeline']])
 paths.extend((T/'models').glob('age_ge50_HGB_full*'))
 src={p.as_posix():sha(p) for p in paths}
 dump(A/'before.json',src)
 save(D/'ablation_configurations.csv',conf)
 save(D/'feature_groups.csv',[dict(group=g,field=k,derived='|'.join(n for n,v in deps.items() if k in v)) for g,fs in groups.items() for k in fs])
 obj=dict(locked_utc=now(),protocol_sha256=sha(doc),sources_sha256=sha(A/'before.json'),config_sha256=sha(D/'ablation_configurations.csv'),groups=groups,dependencies=deps,schemas=sc,configurations=conf,comparisons=[g+' minus Full' for g in groups],primary='roc_auc',secondary='ap balanced_accuracy f1 recall precision brier log_loss fp fn'.split(),budget=dict(main=84,residual=42,total=126,cpu_threads_per_fit=1),sigma=.01,sklearn=sklearn.__version__,threshold='evaluation.choose_threshold',stop='stop affected branch on split, label, schema, leakage, probability, solver or convergence errors. Stop globally on shared hash error.',error_policy='record and skip branch, no fit retries or tuning',test=False)
 dump(Q/'locked_protocol.json',obj);(Q/'locked_protocol.sha256').write_text(sha(Q/'locked_protocol.json'),encoding='ascii')
 print(obj['locked_utc'],sha(Q/'locked_protocol.json'),len(src))
if __name__=='__main__':lock()
