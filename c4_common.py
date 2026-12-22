from c3_run import *
import pipeline_v2_candidate_a as policy
from unittest.mock import patch
import hashlib,json,platform,shutil,zipfile
O=R/'privacy_candidate_a_c4'
P4,D4,A4,F4,L4,M4,V4=[O/k for k in ['protocol','data','audit','figures','reports','models','validation_probabilities']]
doc4=P('C4_CANDIDATE_A_PROTOCOL.md')
guides=[P(k+'.md') for k in ['PROJECT_SCOPE','THESIS_ROADMAP']]
c3hash='77db4f83b11128346bf4624e172248c6209c2f58c4125c24ed87812612c27f19'
conds=['Full','G1','G2','V2'];K=['task','model','seed'];key4=K+['config']
metrics='roc_auc ap pr_auc accuracy precision recall f1 balanced_accuracy brier log_loss fp fn tp tn predicted_positive_rate threshold'.split()
contrasts=[('V2','Full'),('V2','G1'),('V2','G2'),('G1','Full'),('G2','Full')]
cols={c:fields(sc['geography'],c) for c in conds[:3]}
cols['V2']=[f for f in cols['G1'] if f in cols['G2']]
old=rd(D/'validation_metrics.csv')
old=old[old.task.isin(primary)&old.config.isin(conds[:3])].copy()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def get(f):return rd(D4/(f+'.csv'))
def legacy():
 assert __debug__ and sha(Q/'locked_protocol.json')==read(Q/'locked_protocol.sha256')==c3hash==js(A/'audit.json')['lock_sha256']
 assert sha(doc)==lock['protocol_sha256'] and sha(A/'before.json')==lock['sources_sha256']
 for k,h in js(A/'manifest.json')['files'].items():assert sha(Q/k)==h,k
 for r in rd(A/'analysis_code.csv').itertuples():assert sha(r.file)==r.sha256
 src=js(A/'before.json')
 for f in [S,pr.DATASET,P('protocol.py'),P('evaluation.py'),P('c12_check.py')]:assert sha(f)==src[f.as_posix()]
 assert sklearn.__version__==lock['sklearn'] and groups['G1']==list(policy.G1) and groups['G2']==list(policy.G2)
 assert sc['geography']==sc['churn'] and cols['V2']==list(policy.ALLOW)
 assert all(set(v)<=set(policy.INPUTS) for v in deps.values())
 graph=rd(D/'feature_lineage.csv')
 for f,v in deps.items():assert set(graph[graph.destination==f].source)==set(v)
 assert set(rd(D/'feature_inventory.csv').field)==set(cols['Full'])|{'id',*pr.LABELS}
 a=rd(D/'ablation_configurations.csv').merge(rd(A/'convergence.csv'),on=key4,validate='1:1')
 b=old.merge(a,on=key4,validate='1:1')
 assert len(old)==len(b)==36 and set(b[key4].itertuples(index=False,name=None))==set(itertools.product(primary,models,seeds,conds[:3]))
 for r in b.itertuples():
  assert r.passed and r.fields.split('|')==cols[r.config]
  rec=js(Q/'records'/f'{r.seed}_{r.task}_{r.model}_{r.config}.json')
  for k,val in rec['metrics'].items():near(getattr(r,k),val)
  assert r.tn+r.fp+r.fn+r.tp==16000 and r.n_iter<= (150 if r.model=='HGB' else 1000)
def inputs4(s):
 d,tr,va=inputs(s)
 labs={'geography':d.origin_province.eq(pr.HCMC).astype(int),'churn':d.exit.astype(int)}
 for t in primary:
  assert set(labs[t].loc[tr])==set(labs[t].loc[va])=={0,1}
  rows=old[(old.task==t)&(old.seed==s)]
  assert (rows.tp+rows.fn).eq(labs[t].loc[va].sum()).all()
 return d,tr,va,labs
def verify_release(s):
 d,tr,va,labs=inputs4(s)
 # Separate reference path only, never passed to candidate
 ref=full(d,tr,va,s,'geography')
 with patch.object(pr,'tokenize',side_effect=RuntimeError('Token creation forbidden')) as mock:
  a=policy.release(d,s)
  assert list(a)==cols['V2'] and isinstance(a.index,pd.RangeIndex) and not a.attrs
  pd.testing.assert_frame_equal(a,ref[cols['V2']].reset_index(drop=True),check_exact=True)
  for field in policy.G1+policy.G2+pr.LABELS+('id',):
   b=d.copy();b[field]='ignored'
   b['name_token']='ignored';b['address_token']='ignored';b['identifier_digest']='ignored';b['unapproved']='ignored'
   pd.testing.assert_frame_equal(a,policy.release(b,s),check_exact=True)
  assert not mock.called
 for f in pr.NOISE:
  noise=np.random.default_rng(np.random.SeedSequence([s,pr.NOISE.index(f)])).normal(0,.01,80000)[d.index]
  np.testing.assert_array_equal(a[f],d[f].to_numpy()*(1+noise))
 for k,v in zip(policy.DERIVED,[a.balance/(a.monthly_ir+1),.4*a.engagement_score+.4*a.credit_sco+.2*a.tenure_ye,a.risk_score/(a.credit_sco+1)]):np.testing.assert_array_equal(a[k],v)
 assert not a.isna().any().any()
 assert not a.select_dtypes(include='object').apply(lambda col:col.str.fullmatch('[0-9a-fA-F]{32}|[0-9a-fA-F]{64}').any()).any()
 stamp=hashlib.sha256(pd.util.hash_pandas_object(a,index=False).values.tobytes()).hexdigest()
 return dict(seed=s,train=len(tr),validation=len(va),n_fields=len(a.columns),cells_verified=a.size,projection_exact=True,noise_order_verified=True,derived_order_verified=True,independent_mutations=9,token_calls=0,forbidden_fields=0,digest_columns=0,source_index_exported=False,release_sha256=stamp,lookup='Not applicable — field not released')
def freeze():
 assert not O.exists()
 legacy()
 sources={paper,doc4,doc,pr.DATASET,S,*guides,*map(P,['AGENTS.md','README.md','RECOVERY.md','protocol.py','evaluation.py','c12_check.py','pipeline_v2_candidate_a.py','c4_common.py','c4_fit.py','MULTI_ATTRIBUTE_PROXY_AUDIT.md']),*P('.').glob('c3_*.py'),*C.glob('reports/*.md')}
 for root in [Q,B,C]:sources.update(p for p in root.rglob('*') if p.is_file())
 hashes={p.as_posix():sha(p) for p in sorted(sources)}
 checked=[verify_release(s) for s in seeds]
 for f in [P4,D4,A4,F4/'png',F4/'svg',L4,M4,V4,A4/'local']:f.mkdir(parents=True,exist_ok=True)
 save(A4/'leakage_checks.csv',checked)
 dump(A4/'before.json',hashes);shutil.copyfile(doc4,L4/doc4.name)
 params={}
 d,tr,va,labs=inputs4(seeds[0]);x=policy.release(d,seeds[0])
 for l in models:
  pipe=ev.make_model(x,l,seeds[0]);params[l]=pipe[-1].get_params();params[l]['random_state']='seed'
  params[l]['preprocessor']=str(pipe[0])
 cfg=[]
 for t,l,s,c in itertools.product(primary,models,seeds,conds):
  rec=dict(task=t,model=l,seed=s,config=c,source='C3' if c!='V2' else 'new',fields=cols[c])
  rec['fingerprint']=digest([rec,params[l],hashes['evaluation.py'],hashes['protocol.py'],hashes['pipeline_v2_candidate_a.py'],c3hash,hashes[S.as_posix()],hashes[pr.DATASET.as_posix()]])
  cfg.append(rec)
 cfg4=dict(timestamp_utc=now(),study='C4 post hoc validation only, C3 reuse',hypotheses=[line for line in read(doc4).splitlines() if line.startswith('- H')],protocol_sha256=sha(doc4),c3_hash=c3hash,sources_sha256=sha(A4/'before.json'),source_hashes={f:hashes[f] for f in hashes if not f.startswith('runs/') or f in [S.as_posix(),(D/'validation_metrics.csv').as_posix()]},schemas=cols,exclusions=list(policy.G1+policy.G2+pr.LABELS+pr.IDENTITY)+['tokens','mappings','digests','any non-allowlisted field'],unknown_provenance=policy.UNKNOWN,dependencies=deps,configurations=cfg,parameters=params,parameter_scope='new V2 only. C3 controls use their original column indices.',noise=dict(order=pr.NOISE,sigma=.01,rng='seed-and-field'),primary='roc_auc',secondary=metrics[1:],comparisons=contrasts,interaction='V2 - G1 - G2 + Full',stats='paired within seed, 3-seed means and sample SD, no inference or equivalence margin',threshold='evaluation.choose_threshold, supplement V2 at Full cutoff',resource_limits=dict(fits=12,threads=1,device='cpu',test=False),stop='shared hash failure stops all, stop affected branch for release, compatibility, solver, convergence or probability failures, no refit',versions=dict(python=platform.python_version(),sklearn=sklearn.__version__,numpy=np.__version__,pandas=pd.__version__))
 dump(P4/'locked_protocol.json',cfg4);(P4/'locked_protocol.sha256').write_text(sha(P4/'locked_protocol.json'),encoding='ascii')
 print(cfg4['timestamp_utc'],sha(P4/'locked_protocol.json'),len(cfg),len(x.columns),len(hashes))
if __name__=='__main__':freeze()
