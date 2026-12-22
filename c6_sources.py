"""Read local saved project evidence only. Never load estimators or run evaluation code."""
from pathlib import Path as P
import pandas as pd,numpy as np,hashlib,json,ast,zipfile,io,re,itertools,datetime
R=P('runs');Z,B,C,Q,O,T,U,V,H=[R/k for k in ['final_reconstruction','multi_attribute_b4_final','privacy_utility_c1_c2','privacy_diagnostics_c3','privacy_candidate_a_c4','privacy_readiness_c5_1','privacy_robustness_c5_2','privacy_residual_c5_3','final_research_c6']]
D,L,A,J,F=[H/k for k in ['data','reports','audit','dashboard','figures']]
src=P('data/vietnam_bank_churn_2025.csv');sp=Z/'split_indices.csv'
guides=list(map(P,['PROJECT_SCOPE.md','THESIS_ROADMAP.md','README.md','CODEX_START.md','AGENTS.md']))
def read(p):return P(p).read_text(encoding='utf-8-sig')
def sha(p):
 with P(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(p):return json.loads(read(p))
def dump(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def rd(p):return pd.read_csv(p,encoding='utf-8-sig',float_precision='round_trip')
def save(p,a):pd.DataFrame(a).to_csv(p,index=False,encoding='utf-8-sig')
def near(a,b):np.testing.assert_allclose(a,b,rtol=0,atol=1e-12)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def get(p,f):return rd(p/'data'/(f+'.csv'))
def table(f):return rd(D/(f+'.csv'))
def sources():
 assert not (H/'manifest.json').exists()
 for p in [A,D,L,J,F]:p.mkdir(parents=True,exist_ok=True)
 hist={};pins=[]
 def pin(f,v,fromfile):
  f=P(f)
  if '..' in f.parts or f.is_absolute() or f in guides:return
  assert f.resolve().is_relative_to(P.cwd().resolve())
  if f not in hist:hist[f]=sha(f)
  if hist[f]!=v:pins.append((str(f),str(fromfile),v,hist[f]))
 for x in [B,C,Q,O,T,U,V]:
  f=x/'audit/manifest.json'
  for k,v in js(f)['files'].items():pin(x/k,v if isinstance(v,str) else v['sha256'],f)
  hist[f]=sha(f)
 for f in [V/'audit/before.json',U/'audit/history.json',T/'audit/before.json']:
  for k,v in js(f).items():pin(k,v,f)
 for row in rd(B/'audit/source_integrity.csv').itertuples():pin(row.path,row.after_sha256,'B4')
 for f in [U/'audit/code.csv',V/'audit/code.csv',T/'audit/analysis_files.csv',Q/'audit/analysis_code.csv']:
  for row in rd(f).itertuples():pin(row.file,row.sha256,f)
 for k,v in js(V/'audit/audit.json')['guides'].items():assert sha(k)==v
 assert sha(src)==js(Z/'run.json')['dataset_sha256']=='a5f4fed25cef97024b257c79be72651bc16fada2df1a395b8a4a8b0ba889db40'
 assert sha(sp)=='65ad70554acf6d4cc88ffc970debf62f47c09ffc3f3b1abf10c12931835db2ab'
 assert not pins,pins[:4]
 docs=set(P('.').glob('*.md'))|{p for p in R.rglob('*.md') if H not in p.parents}
 texts={f:read(f) for f in docs if f.name!='RESEARCH_FREEZE.md'}
 save(A/'documents.csv',[dict(file=f.as_posix(),sha256=sha(f),characters=len(t),heading=t.strip().splitlines()[0][:140] if t.strip() else '') for f,t in sorted(texts.items())])
 for f in [*texts,*P('.').glob('*.py'),*P('.').glob('FJCAI2027_*.zip'),*Z.glob('*.*')]:
  if f in guides or f.name.startswith('c6_'):continue
  if f.suffix=='.py':ast.parse(read(f))
  hist[f]=sha(f)
 dump(A/'historical_hashes.json',{f.as_posix():v for f,v in sorted(hist.items())})
 dump(A/'guides_before.json',{str(f):sha(f) for f in guides})
 print(len(hist),len(texts),sum(map(len,texts.values())))
if __name__=='__main__':sources()
