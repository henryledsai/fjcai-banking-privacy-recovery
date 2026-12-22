from pathlib import Path as P
import hashlib,json,zipfile,itertools,xml.etree.ElementTree as ET
import pandas as pd,numpy as np
import protocol as pr
from evaluation import choose_threshold,measure,threshold_candidates
from sklearn.metrics import log_loss,brier_score_loss
R=P('runs');Z=R/'final_reconstruction';B=R/'multi_attribute_b4_final';C=R/'privacy_utility_c1_c2'
D,A,L,J,F=[C/k for k in ['data','audit','reports','dashboard_data','figures']]
paper=P('../../../FINAL_NCKH_FJCAI2027.docx')
guides=list(map(P,['README.md','PROJECT_SCOPE.md','THESIS_ROADMAP.md']))
def sha(p):
 with P(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return p.read_text(encoding='utf-8-sig')
def rd(p):return pd.read_csv(p,float_precision='round_trip',encoding='utf-8-sig')
def js(p):return json.loads(read(p))
def dump(p,obj):p.write_text(json.dumps(obj,allow_nan=False,indent=2,ensure_ascii=False),encoding='utf8')
def save(p,a):pd.DataFrame(a).to_csv(p,index=False,encoding='utf-8-sig',na_rep='NA')
def near(a,b):np.testing.assert_allclose(a,b,rtol=0,atol=1e-12)
models=['LR','HGB'];seeds=[42,43,44];tasks=['geography','churn'];cond=list(pr.CONDITIONS);canon=list(dict.fromkeys(x[0] for x in pr.CONDITIONS.values()))
key=['task','model','seed'];pk=key+['fit_condition'];feat=['balance_income_ratio','customer_value_score','risk_credit_ratio']
def run():
 for p in [A,L,J,D,F/'png',F/'svg']:p.mkdir(parents=True,exist_ok=True)
 sources={paper,pr.DATASET,*guides,R/'reconstruction_check_080615/paper_audit/reconstruction_protocol.md',*map(P,['RECOVERY.md','AGENTS.md','MULTI_ATTRIBUTE_PROXY_AUDIT.md','protocol.py','evaluation.py','audit.py','report.py','main.py'])}
 for root in [B,Z]:sources.update(p for p in root.rglob('*') if p.is_file())
 hashes={p.as_posix():sha(p) for p in sorted(sources)}
 for p in sources:
  if p.suffix in ('.py','.md'):assert read(p).strip()
 for k,h in js(B/'audit/manifest.json')['files'].items():assert hashes[(B/k).as_posix()]==h
 old=rd(B/'audit/source_integrity.csv').set_index('path')
 matched=[k for k in hashes if k in old.index and k not in [p.name for p in guides]]
 for k in matched:assert hashes[k]==old.loc[k,'after_sha256'],k
 if not (A/'before.json').exists():dump(A/'before.json',hashes)
 xml=ET.fromstring(zipfile.ZipFile(paper).read('word/document.xml'))
 txt=' '.join(t.text or '' for t in xml.findall('.//{*}t'))
 assert 'Controlled Attribute-Inference Evaluation' in txt and 'churn' in txt.lower()
 run=js(Z/'run.json');df,y,h=pr.load_data(pr.DATASET)
 assert h==run['dataset_sha256']==pr.DATA_SHA256 and df.shape==(80000,26)
 assert (run['seeds'],run['fits'],run['metric_records'],run['sigma'],run['noise_scheme'],run['bootstrap'])==(seeds,60,108,.01,'seed-and-field',200)
 split=rd(Z/'split_indices.csv');assert len(split)==240000
 schema=rd(B/'master/schemas.csv').query('target=="Geographic"').field.tolist()
 reps=[];ids={};cols={}
 for s in seeds:
  for part,idx in zip(['train','validation','test'],pr.make_split(y,s)):
   rows=split[(split.seed==s)&(split.partition==part)].row_index.to_numpy()
   np.testing.assert_array_equal(rows,idx);ids[s,part]=rows
  assert len(set(np.concatenate([ids[s,p] for p in ['train','validation','test']])))==80000
  frames={}
  for c,(k,ops) in pr.CONDITIONS.items():
   a=pr.release_features(df,c,s,run['sigma'],run['noise_scheme'])
   assert list(a)==[v for v in schema if not ('delete' in ops and v in pr.DIRECT)]
   assert not set(a).intersection(pr.LABELS+pr.IDENTITY)
   if c==k:frames[c]=a
   else:pd.testing.assert_frame_equal(frames[k],a,check_exact=True)
   cols[c]=list(a)
   digest=hashlib.sha256(pd.util.hash_pandas_object(a,index=True).values.tobytes()).hexdigest()
   reps.append(dict(seed=s,condition=c,fit_condition=k,columns=len(a.columns),frame_hash=digest))
  assert len({r['frame_hash'] for r in reps if r['seed']==s})==5
  for field in schema:
   if field in pr.DIRECT:
    assert frames['token-only'][field].equals(frames['full'][field])
    for c in ['token-only','full']:np.testing.assert_array_equal(pd.factorize(frames[c][field])[0],pd.factorize(df[field])[0])
   else:
    for c0,c1 in [('raw','token-only'),('noise-only','full'),('raw','identifier-deletion')]:assert frames[c0][field].equals(frames[c1][field])
   if field not in [*pr.NOISE,*feat]:assert frames['raw'][field].equals(frames['noise-only'][field])
  del frames
 save(A/'representation_checks.csv',reps)
 save(D/'representation_mapping.csv',[dict(condition=c,fit_condition=k,operations='+'.join(ops) or 'none',alias=c!=k,n_fields=len(cols[c]),schema='|'.join(cols[c]),probabilities='shared canonical' if c!=k else 'saved') for c,(k,ops) in pr.CONDITIONS.items()])
 m=rd(Z/'metrics.csv');m['source_line']=range(2,len(m)+2)
 assert len(m)==108 and set(m[key+['condition']].itertuples(index=False,name=None))==set(itertools.product(tasks,models,seeds,cond))
 for r in m.itertuples():assert r.fit_condition==pr.CONDITIONS[r.condition][0]
 stat=rd(Z/'summary.csv');assert len(stat)==36
 for r in stat.itertuples():
  g=m[(m.task==r.task)&(m.model==r.model)&(m.condition==r.condition)]
  for col in stat.columns[3:]:
   field,fn=col.rsplit('_',1);near(getattr(r,col),getattr(g[field],fn)())
 fits=set(itertools.product(tasks,models,seeds,canon));extra=[];tested={};tie={}
 for part in ['validation','test']:
  z=rd(Z/(part+'_probabilities.csv.gz'));groups=z.groupby(pk,sort=False)
  assert len(z)==960000 and set(groups.groups)==fits
  for k,g in groups:
   t,model,s,c=k;idx=ids[s,part];p=g.probability.to_numpy();truth=g.label.to_numpy()
   np.testing.assert_array_equal(g.row_index,idx);np.testing.assert_array_equal(truth,y[t].to_numpy()[idx])
   assert np.isfinite(p).all() and g.probability.between(0,1).all()
   b=m[(m.task==t)&(m.model==model)&(m.seed==s)&(m.fit_condition==c)]
   th=b.threshold.iloc[0];assert b.threshold.eq(th).all()
   if part=='validation':
    assert choose_threshold(truth,p)==th and g.threshold.eq(th).all()
    _,ba,tied=threshold_candidates(truth,p)
    tie[k]=dict(validation_max_ba=ba.max(),validation_tied_cutoffs=len(np.unique(tied)))
   else:
    res=measure(truth,p,th)
    for f,v in res.items():near(b[f],v)
    tested[k]=p
    extra.append(dict(zip(pk,k),accuracy=(res['tn']+res['tp'])/len(p),brier=brier_score_loss(truth,p),log_loss=log_loss(truth,p),predicted_positive_rate=(p>=th).mean(),**tie[k]))
 m=m.merge(pd.DataFrame(extra),on=pk,validate='m:1')
 save(D/'conditions_108.csv',m)
 save(A/'token_probability_checks.csv',[dict(task=t,model=l,seed=s,left=a,right=b,exact_equal_count=int((tested[t,l,s,a]==tested[t,l,s,b]).sum()),max_abs_diff=abs(tested[t,l,s,a]-tested[t,l,s,b]).max()) for t,l,s in itertools.product(tasks,models,seeds) for a,b in [('token-only','raw'),('full','noise-only')]])
 dump(A/'checks.json',dict(dataset_sha256=h,split_sha256=sha(Z/'split_indices.csv'),B4_manifest_files=len(js(B/'audit/manifest.json')['files']),matched_B4_snapshot=len(matched),seeds=seeds,conditions=9,representations_per_seed=5,fits=60,metric_rows=108,summary_rows=36,validation_rows=960000,test_rows=960000,validation_thresholds_checked=60,alias_frame_checks=12,interaction_design_verified=True))
 print('verified')
if __name__=='__main__':run()
