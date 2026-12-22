from c12_data import *
import re,statistics as st,posixpath
from PIL import Image
assert __debug__
def get(name):return rd(D/(name+'.csv'))
before=js(A/'before.json');after={k:sha(k) for k in before}
changed=[k for k in before if before[k]!=after[k]]
assert set(changed)=={p.name for p in guides}
save(A/'source_integrity.csv',[dict(path=k,before=h,after=after[k],status='guidance_updated' if k in changed else 'unchanged') for k,h in before.items()])
for k,v in js(B/'audit/manifest.json')['files'].items():assert sha(B/k)==v
a=get('component_contrasts');g=get('interaction');pu=get('privacy_utility_6');sm=get('privacy_utility_summary')
assert len(pu)==6 and len(a)==96 and len(g)==12 and len(sm)==2
for df,ks in [(a,key+['contrast']),(g,key),(pu,['model','seed']),(m,key+['condition'])]:assert not df.duplicated(ks).any()
raw=rd(Z/'metrics.csv');pd.testing.assert_frame_equal(m[raw.columns],raw,check_exact=True)
z=m.set_index(key+['condition'])
for r in a.itertuples():
 k=(r.task,r.model,r.seed)
 assert (r.left,r.right)==ctr[r.contrast-1]
 near([getattr(r,'delta_'+c) for c in metrics],z.loc[k+(r.left,),metrics].astype(float)-z.loc[k+(r.right,),metrics].astype(float))
for r in g.itertuples():
 k=(r.task,r.model,r.seed)
 def vals(c):return z.loc[k+(c,),metrics].astype(float)
 near([getattr(r,c) for c in metrics],vals('full')-vals('token-only')-vals('noise-only')+vals('raw'))
for r in pu.itertuples():
 for task,kind in zip(tasks,['privacy','utility']):
  v=[z.loc[(task,r.model,r.seed,c),'roc_auc'] for c in ['raw','full']]
  near([getattr(r,c+'_auc_'+kind) for c in ['raw','full','delta']],[*v,v[1]-v[0]])
for tab,summ,keys in [(pu,sm,['model']),(a,get('component_summary'),key[:2]+['contrast']),(m,get('condition_summary'),key[:2]+['condition']),(g,get('interaction_summary'),key[:2]),(pd.concat([get('geographic_comparison'),get('churn_comparison')]),get('metric_summary'),key[:2])]:
 for _,r in summ.iterrows():
  subset=tab
  for k in keys:subset=subset[subset[k]==r[k]]
  assert len(subset)==3
  for k in summ:
   if k.endswith('_mean'):
    c=k[:-5];v=subset[c].tolist();near([r[k],r[c+'_std']],[st.mean(v),st.stdev(v)])
for k,expected in [('privacy_utility',pu),('component_analysis',a)]:
 d=js(J/(k+'.json'));pd.testing.assert_frame_equal(pd.DataFrame(d),expected,check_dtype=False,check_exact=True)
assert len(list(L.glob('*.md')))==5
links=[]
ntables=0
for path in [*guides,*L.glob('*.md')]:
 s=read(path)
 for v in re.findall(r'\]\(([^)]+)\)',s):
  if not v.startswith('http'):links.append((path,v))
 for block in re.findall(r'(?m)(?:^\|[^\n]+(?:\n|$))+',s):
  lines=block.strip().splitlines()
  assert len(lines)>1 and len(set(l.count('|') for l in lines))==1 and re.fullmatch(r'[ |:\-]+',lines[1]),(path,lines[:2])
  ntables+=1
caps=rd(F/'captions.csv');assert len(caps)==14
for k in caps.figure:
 with Image.open(F/'png'/(k+'.png')) as im:im.load();assert min(im.info['dpi'])>=299
 assert ET.parse(F/'svg'/(k+'.svg')).getroot().tag.endswith('svg')
idx=[]
for p in [paper,*[P(n+'.py') for n in ['main','protocol','evaluation','report','audit']],*[Z/v for v in ['run.json','metrics.csv','summary.csv','split_indices.csv','test_probabilities.csv.gz','validation_probabilities.csv.gz','paired_auc_intervals.csv']],*[B/v for v in ['master/experiments_360.csv','master/paired_main_180.csv','master/schemas.csv','statistics/churn_input.csv','statistics/seed_overlap.csv','statistics/per_class.csv','ablation/monthly_ir_12.csv','ablation/monthly_ir_pairs_12.csv']],P('MULTI_ATTRIBUTE_PROXY_AUDIT.md'),*sorted(D.glob('*.csv')),*sorted(L.glob('*.md')),*sorted(P('.').glob('c12_*.py'))]:
 idx.append(dict(scope='C1-C2' if C in p.parents or p.name.startswith('c12_') else 'reference',workspace_path=p.as_posix(),sha256=sha(p),rows=len(rd(p)) if p.suffix=='.csv' else None))
save(A/'evidence_index.csv',idx)
dump(A/'audit.json',dict(**checks,c1_records=24,c1_pairs=6,geographic_historical_intervals=6,new_bootstrap=False,component_contrasts=96,interactions=12,summary_rechecked=True,markdown_tables_verified=ntables,local_links_checked=True,source_files_checked=len(before),changed_guidance=changed,other_changes=0,figures_per_format=14,dashboard_csv_parity=True,model_execution=False,c3_executed=False))
for path,v in links:assert (path.parent/v.split('#')[0]).exists(),(path,v)
(C/'REVIEW.md').write_text("""# Hồ sơ đánh giá C1–C2

Bắt đầu từ [kết quả ghép](reports/C1_PRIVACY_UTILITY_REPORT.md) và [thành phần](reports/C2_PROTECTION_COMPONENT_ANALYSIS.md). [Mười một câu trả lời](reports/C2_SCIENTIFIC_LIMITATIONS.md) tách kết luận và giới hạn. [Đề xuất C3](reports/C3_DIAGNOSTIC_AND_IMPROVEMENT_PROPOSAL.md) chưa triển khai.

Dữ liệu trong data là thống kê tổ hợp hoặc trung bình qua seed. Cột source_line đếm từ 1 gồm tiêu đề metrics.csv. Xem [chú thích hình](figures/captions.csv), [kết quả kiểm tra](audit/audit.json) và [chỉ mục](audit/evidence_index.csv). Đường dẫn nguồn tham chiếu workspace, không phải thành phần bắt buộc của ZIP. SHA256SUMS bao phủ mọi thành phần khác trong ZIP. audit/manifest.json bao phủ cây C1–C2 trừ chính manifest.
""",encoding='utf8')
parts={p.relative_to(C).as_posix():p.read_bytes() for p in sorted(C.rglob('*')) if p.is_file() and p!=A/'manifest.json'}
digest=lambda b:hashlib.sha256(b).hexdigest()
dump(A/'manifest.json',dict(algorithm='SHA-256',files={k:digest(v) for k,v in parts.items()}))
parts['audit/manifest.json']=(A/'manifest.json').read_bytes()
for k,b in parts.items():
 assert P(k).suffix in ['.csv','.json','.md','.png','.svg']
 if k.endswith('.csv'):
  frame=rd(C/k);assert len(frame)<500 and not set(frame.columns).intersection(['row_index','probability','customer_id','label','address','full_name','token'])
 if k.endswith('.json'):json.loads(b,parse_constant=lambda n:(_ for _ in ()).throw(ValueError(n)))
 if k.endswith('.md'):
  for v in re.findall(r'\]\(([^)]+)\)',b.decode()):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),v)) in parts
 if not k.endswith('.png'):assert not re.search(rb'hf_[A-Za-z0-9]{20,}|[A-Za-z]:[\\/]Users[\\/]|-----BEGIN .*PRIVATE KEY',b),k
parts['SHA256SUMS']=''.join(digest(v)+'  '+k+'\n' for k,v in sorted(parts.items())).encode()
dest=P('FJCAI2027_C1_C2_RESEARCH_REVIEW.zip')
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as archive:
 for k,v in parts.items():archive.writestr(k,v)
with zipfile.ZipFile(dest) as archive:
 assert archive.testzip() is None and set(archive.namelist())==set(parts) and len(archive.namelist())==len(parts)
 for line in archive.read('SHA256SUMS').decode().splitlines():
  h,k=line.split('  ',1);assert digest(archive.read(k))==h
 for k,h in json.loads(archive.read('audit/manifest.json'))['files'].items():assert digest(archive.read(k))==h
dest.with_suffix('.zip.sha256').write_text(sha(dest)+'  '+dest.name+'\n',encoding='ascii')
print(len(parts),dest.stat().st_size,sha(dest),ntables,len(before))


