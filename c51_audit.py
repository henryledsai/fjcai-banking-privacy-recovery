"""Read-only audit of saved evidence. No ML imports, splitting, model execution or scoring."""
from pathlib import Path as P
import numpy as np,pandas as pd,xml.etree.ElementTree as ET
import os,collections,json,hashlib,zipfile,csv,itertools,re,ast,io
R=P('runs');B=R/'multi_attribute_b4_final';C=R/'privacy_utility_c1_c2';Q=R/'privacy_diagnostics_c3';O=R/'privacy_candidate_a_c4'
Z=R/'final_reconstruction';T=R/'privacy_readiness_c5_1';D=T/'data';A=T/'audit';L=T/'reports'
paper=P('../../../FINAL_NCKH_FJCAI2027.docx');raw=P('data/vietnam_bank_churn_2025.csv')
guides=[P('PROJECT_SCOPE.md'),P('THESIS_ROADMAP.md')]
def sha(p):
 with P(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return P(p).read_text(encoding='utf-8-sig')
def js(p):return json.loads(read(p))
def dump(p,o):p.write_text(json.dumps(o,allow_nan=False,ensure_ascii=False,indent=2),encoding='utf8')
def rd(p):return pd.read_csv(p,encoding='utf-8-sig',float_precision='round_trip')
def save(p,a):pd.DataFrame(a).to_csv(p,index=False,encoding='utf-8-sig',na_rep='NA')
def data(k):return rd(D/(k+'.csv'))
def near(a,b):np.testing.assert_allclose(a,b,atol=1e-12,rtol=0)
def source_check():
 for d in [D,A,L]:d.mkdir(parents=True,exist_ok=True)
 docs=[*map(P,'AGENTS.md CODEX_START.md PROJECT_SCOPE.md THESIS_ROADMAP.md README.md RECOVERY.md C3_DIAGNOSTIC_PROTOCOL.md C4_CANDIDATE_A_PROTOCOL.md EXTENDED_ATTRIBUTE_RESOURCE_ESTIMATE.md MULTI_ATTRIBUTE_B2_PROTOCOL.md EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md MULTI_ATTRIBUTE_PROXY_AUDIT.md EXTENDED_ATTRIBUTE_LEAKAGE_AUDIT.md optionB/README.md'.split()),*[f for d in [B,C,Q,O] for f in d.glob('reports/*.md')]]
 code=[P(k) for k in ['pipeline_v2_candidate_a.py','protocol.py','evaluation.py','main.py','c12_check.py','c3_run.py','c3_lock.py','c4_common.py','c4_fit.py','c4_analysis.py','c4_verify.py']]
 sources=set([paper,*docs,*code,raw])
 xml=ET.fromstring(zipfile.ZipFile(paper).read('word/document.xml'));s=' '.join(n.text or '' for n in xml.findall('.//{*}t'))
 assert 'Controlled Attribute-Inference Evaluation' in s and 'churn' in s.lower()
 print(s[:87],len(s))
 log=[dict(document=paper.name,characters=len(s),sections=len(xml.findall('.//{*}p')),sha256=sha(paper))]
 for p in docs:
  t=read(p);log.append(dict(document=p.as_posix(),characters=len(t),sections=sum(x.startswith('#') for x in t.splitlines()),sha256=sha(p)))
 save(A/'document_index.csv',log)
 for f in code:ast.parse(read(f))
 for root in [B,C,Q,O]:
  m=js(root/'audit/manifest.json')['files']
  for k,h in m.items():assert sha(root/k)==(h['sha256'] if isinstance(h,dict) else h),k
  print(root,len(m),js(root/'audit/audit.json').get('phase'))
  sources.update(p for p in root.rglob('*') if p.is_file())
 for f,h in js(O/'audit/before.json').items():
  if P(f) not in guides:assert sha(f)==h,f
 for p in [Q,O/'protocol']:
  assert sha(p/'locked_protocol.json')==read(p/'locked_protocol.sha256').strip()
 assert sha(Q/'locked_protocol.json')=='77db4f83b11128346bf4624e172248c6209c2f58c4125c24ed87812612c27f19'
 c4=js(O/'protocol/locked_protocol.json')
 assert sha(O/'protocol/locked_protocol.json')=='8e14d187d327a4b424e017f14a7e739906f46b1c6034e143b714f0446ec1786e'
 assert c4['protocol_sha256']==sha('C4_CANDIDATE_A_PROTOCOL.md')
 assert c4['sources_sha256']==sha(O/'audit/before.json')
 for k,h in c4['source_hashes'].items():
  if P(k) not in guides:assert sha(k)==h,k
 const={e.targets[0].id:ast.literal_eval(e.value) for e in ast.parse(read('pipeline_v2_candidate_a.py')).body if isinstance(e,ast.Assign) and isinstance(e.value,ast.Tuple)}
 assert list(const['INPUTS']+const['DERIVED'])==c4['schemas']['V2']
 mat=rd(O/'data/feature_release_matrix.csv');assert mat[mat.V2!='absent'].field.tolist()==c4['schemas']['V2']
 assert set(mat[mat.provenance=='unknown provenance'].field)==set(const['UNKNOWN'])
 save(D/'candidate_schema.csv',mat)
 assert sha(raw)==js(Z/'run.json')['dataset_sha256']==c4['source_hashes'][raw.as_posix()]
 assert sha(Z/'split_indices.csv')==c4['source_hashes'][(Z/'split_indices.csv').as_posix()]
 for p,n in [(B/'master/experiments_360.csv',360),(B/'ablation/monthly_ir_12.csv',12),(C/'data/conditions_108.csv',108),(Q/'data/validation_metrics.csv',126),(O/'data/validation_metrics_48.csv',48)]:
  assert len(rd(p))==n
 sources.update([Z/'run.json',Z/'split_indices.csv'])
 inventory=[];splits=[];root=P('../..').resolve();extensions=collections.Counter()
 def inspect(name,kind,size,head):
  header=set(head.decode('utf-8-sig',errors='ignore').splitlines()[0].strip().split(',')) if head else set()
  match=len(header.intersection({'origin_province','exit','full_name','balance','credit_sco','monthly_ir','age','occupation','gender','id'}))
  if match>=5 or kind=='archive' or name.endswith(('.parquet','.xlsx','.sav','.dta','.sql','.db','.feather','.arff','.jsonl')):inventory.append(dict(path=name,kind=kind,bytes=size,benchmark_columns_matched=match))
 for d,folders,fs in os.walk(root):
  folders[:]=[f for f in folders if not f.startswith(('.venv','.git','__pycache__','.cache')) and not P(d,f).is_symlink() and P(d,f)!=T.resolve()]
  for fn in fs:
   f=P(d,fn);name=f.relative_to(root).as_posix()
   if f.is_symlink() or fn.startswith('FJCAI2027_C5_1_'):continue
   extensions[f.suffix]+=1
   if fn=='split_indices.csv':splits.append(f.relative_to(P.cwd()))
   if f.suffix=='.zip':
    with zipfile.ZipFile(f) as z:
     inspect(name,'archive',f.stat().st_size,b'')
     for entry in z.infolist():
      if entry.filename.endswith('.csv') and 'probabilit' not in entry.filename.lower():
       with z.open(entry) as st:inspect(name+'!'+entry.filename,'member',entry.file_size,st.readline(4096))
   elif f.suffix=='.csv' and 'probabilit' not in fn.lower():
    with f.open('rb') as st:inspect(name,'file',f.stat().st_size,st.readline(4096))
   elif f.suffix not in ['.csv','.zip']:inspect(name,'file',f.stat().st_size,b'')
 print('inventory',[(r['path'][-49:],r['benchmark_columns_matched']) for r in inventory])
 save(A/'source_candidates.csv',inventory);dump(A/'project_file_types.json',dict(extensions))
 # No non-ID data columns are loaded from the input CSV.
 idonly=pd.read_csv(raw,usecols=['id']);assert len(idonly)==80000 and idonly.id.is_unique and not idonly.id.isna().any()
 base=rd(Z/'split_indices.csv');assert len(base)==240000
 groups=['train','validation','test'];seeds=[42,43,44];parts={}
 for s in seeds:
  for k,n in zip(groups,[48000,16000,16000]):
   ix=base.loc[(base.seed==s)&(base.partition==k),'row_index']
   parts[s,k]=set(ix);assert len(parts[s,k])==len(ix)==n
  assert set.union(*(parts[s,k] for k in groups))==set(range(80000))
 align=[]
 for p in sorted(splits):
  a=rd(p);ref=base[base.seed.isin(a.seed.unique())].reset_index(drop=True)
  assert not a.duplicated().any() and len(a.merge(ref,validate='1:1'))==len(a)
  align.append(dict(file=p.as_posix(),rows=len(a),sha256=sha(p),relation='exact_order' if a.equals(ref) else 'subset_or_reordered'))
 sources.update(splits)
 save(D/'split_artifacts.csv',align)
 cross=[]
 for (s,k),u in parts.items():
  for (t,l),v in parts.items():cross.append(dict(seed1=s,part1=k,seed2=t,part2=l,n1=len(u),n2=len(v),shared=len(u&v),fraction_first=len(u&v)/len(u),jaccard=len(u&v)/len(u|v)))
 save(D/'partition_overlap.csv',cross)
 pivot=base.pivot(index='row_index',columns='seed',values='partition');counts=pd.DataFrame({k:(pivot==k).sum(axis=1) for k in groups})
 save(D/'three_seed_patterns.csv',pivot.value_counts().rename('records').reset_index())
 save(D/'exposure_patterns.csv',counts.value_counts().rename('records').reset_index())
 exposure=[]
 for k in groups:
  exposure.append(dict(part=k,unique_rows=int((counts[k]>0).sum()),**{f'times_{i}':int((counts[k]==i).sum()) for i in range(4)}))
 save(D/'exposure.csv',exposure)
 assert (counts.test==0).sum()==41010 and (counts.train+counts.validation+counts.test).eq(3).all()
 print(len(splits),collections.Counter(a['relation'] for a in align),exposure)
 print(pd.DataFrame(cross).query('seed1<seed2').pivot(index=['seed1','seed2','part1'],columns='part2',values='shared'))
 hashes={p.as_posix():sha(p) for p in sorted(sources)}
 if not (A/'before.json').exists():dump(A/'before.json',hashes)
if __name__=='__main__':source_check()
