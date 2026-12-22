from c3_results import *
import statistics as st,zipfile,hashlib,re,posixpath,xml.etree.ElementTree as ET
from PIL import Image
assert __debug__
before=js(A/'before.json');after={k:sha(k) for k in before}
changed=[k for k in before if before[k]!=after[k]]
assert set(changed)=={'PROJECT_SCOPE.md','THESIS_ROADMAP.md'}
save(A/'source_integrity.csv',[dict(workspace_path=k,before=h,after=after[k],changed=k in changed) for k,h in before.items()])
for d in [B,C]:
 for k,h in js(d/'audit/manifest.json')['files'].items():assert sha(d/k)==h
assert sha(Z/'validation_probabilities.csv.gz')==js(C/'audit/before.json')[(Z/'validation_probabilities.csv.gz').as_posix()]
assert sha(doc)==sha(Q/doc.name)==lock['protocol_sha256'] and sha(Q/'locked_protocol.json')==read(Q/'locked_protocol.sha256') and sha(A/'before.json')==lock['sources_sha256'] and sha(D/'ablation_configurations.csv')==lock['config_sha256']
v=data('validation_metrics');cv=rd(A/'convergence.csv');a=data('ablation_configurations');su=data('summary')
assert len(v)==len(a)==len(cv)==126 and cv.passed.all() and cv.start.min()>lock['locked_utc']
assert len(list((Q/'records').glob('*.started')))==120 and (cv.source=='reuse_B33').sum()==6
assert len(a.merge(v,on=keys,validate='1:1'))==126 and v.task.isin(primary).sum()==84 and len(su)==42
assert len(data('feature_inventory'))==29 and len(data('feature_train_stats'))==87 and not rd(A/'train_proxy_checks.csv').train_label_copy.any()
assert all(v[lock['secondary']+['roc_auc']].notna().all()) and v.roc_auc.between(0,1).all()
for r in v.itertuples():
 assert r.tn+r.tp+r.fp+r.fn==16000
 near([r.precision,r.recall,r.f1,r.balanced_accuracy],[r.tp/(r.tp+r.fp),r.tp/(r.tp+r.fn),2*r.tp/(2*r.tp+r.fp+r.fn),.5*(r.tp/(r.tp+r.fn)+r.tn/(r.tn+r.fp))])
 res=js(Q/'records'/f'{r.seed}_{r.task}_{r.model}_{r.config}.json')
 for k,val in res['metrics'].items():near(getattr(r,k),val)
for row in su.itertuples():
 subset=v[(v.task==row.task)&(v.model==row.model)].set_index(['config','seed'])
 for k in ['roc_auc',*lock['secondary'],'threshold']:
  vals=[subset.loc[(row.config,s),k] for s in seeds]
  delta=[float(val)-subset.loc[('Full',s),k] for s,val in zip(seeds,vals)]
  for name,arr in [(k,vals),('delta_'+k,delta)]:
   vals2=list(map(float,arr));near([getattr(row,name+'_mean'),getattr(row,name+'_std')],[st.mean(vals2),st.stdev(vals2)])
assert [len(data(k)) for k in ['privacy_effects','utility_effects','residual_risk','paired_effects','pareto']]==[72,36,36,42,14]
for r in data('paired_effects').itertuples():
 for t,k in zip(primary,['privacy','utility']):
  sel=v[(v.task==t)&(v.model==r.model)&(v.seed==r.seed)].set_index('config')
  near(getattr(r,'delta_'+k),sel.at[r.config,'roc_auc']-sel.at['Full','roc_auc'])
for _,g in data('pareto').groupby('model'):
 for r in g.itertuples():assert r.pareto== (not any(o.privacy<=r.privacy and o.utility>=r.utility and (o.privacy<r.privacy or o.utility>r.utility) for o in g.itertuples()))
for r in data('token_linkability_summary').itertuples():
 near([r.coverage,r.conditional_accuracy],[r.covered/16000,r.correct/r.covered]);assert r.equality_preserved
for r in rd(F/'captions.csv').itertuples():
 with Image.open(F/'png'/(r.file+'.png')) as im:im.load();assert min(im.info['dpi'])>299
 assert ET.parse(F/'svg'/(r.file+'.svg')).getroot().tag.endswith('svg')
assert len(list(L.glob('*.md')))==7 and len(rd(F/'captions.csv'))==8
(Q/'REVIEW.md').write_text("""# Đánh giá C3

Bắt đầu với [bảng hiệu nhóm](reports/C3_GROUP_ABLATION_REPORT.md), [kiểm toán](reports/C3_SCIENTIFIC_AUDIT.md) và [đề xuất](reports/C3_PIPELINE_V2_PROPOSAL.md). Đây là chẩn đoán validation hậu nghiệm. Không có kết quả test mới.

Tên G1–G6 trong bảng là nhóm bị loại. Full giữ toàn bộ schema nhiệm vụ. privacy và utility là ROC-AUC địa lý và churn, các biến delta lấy cấu hình trừ Full. Xem [khóa](locked_protocol.json) và [danh sách trường](data/ablation_configurations.csv). Tệp kiểm tra nguồn dùng đường dẫn workspace để truy vết. SHA256SUMS bao phủ toàn bộ thành phần còn lại. Manifest không tự băm chính nó.
""",encoding='utf8')
nt=0
links=[]
for p in [*Q.rglob('*.md'),P('PROJECT_SCOPE.md'),P('THESIS_ROADMAP.md')]:
 text=read(p)
 for t in re.findall(r'\]\(([^)]+)\)',text):
  if not t.startswith('http'):links.append((p,t))
 for block in re.findall(r'(?m)(?:^\|[^\n]+(?:\n|$))+',text):
  lines=block.strip().splitlines();assert len(lines)>=2 and len({l.count('|') for l in lines})==1 and re.fullmatch('[ |:-]+',lines[1]),(p,lines[:2]);nt+=1
save(A/'analysis_code.csv',[dict(file=p.name,sha256=sha(p)) for p in sorted(P('.').glob('c3_*.py'))])
dump(A/'audit.json',dict(protocol_locked=lock['locked_utc'],lock_sha256=sha(Q/'locked_protocol.json'),first_execution=cv.start.min(),validation_only=True,test_scoring=False,models=models,configs=126,main=84,residual=42,new_fits=120,reused=6,blocked=0,all_converged=True,rows_per_train=48000,rows_per_validation=16000,features=29,summaries=42,group_effects=108,main_ablated_pairs=36,paired_including_baselines=42,figures=8,markdown_tables=nt,source_files=len(before),changed=changed,legacy_manifests_verified=True,old_validation_hash_matches_C1=True,summary_and_counts_rechecked=True,token_lookup_aggregate_only=True,pipeline_v2_implemented=False,c4_started=False))
for p,t in links:assert (p.parent/t.split('#')[0]).exists(),(p,t)
parts={p.relative_to(Q).as_posix():p.read_bytes() for p in sorted(Q.rglob('*')) if p.is_file() and 'records' not in p.parts and p!=A/'manifest.json'}
h=lambda b:hashlib.sha256(b).hexdigest()
dump(A/'manifest.json',dict(algorithm='SHA-256',files={k:h(v) for k,v in parts.items()}))
parts['audit/manifest.json']=(A/'manifest.json').read_bytes()
for k,b in parts.items():
 assert P(k).suffix in ['.md','.csv','.svg','.png','.json','.sha256']
 if k.endswith('.md'):
  for t in re.findall(r'\]\(([^)]+)\)',b.decode('utf-8-sig')):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),t)) in parts
 if k.endswith('.csv'):
  df=rd(Q/k);assert len(df)<500 and not set(df.columns).intersection({'row_index','id','probability','label','full_name','address','token','mapping'})
 if not k.endswith('.png'):assert not re.search(rb'hf_[A-Za-z0-9]{20,}|[A-Za-z]:[\\/]Users[\\/]|-----BEGIN .*PRIVATE KEY',b)
parts['SHA256SUMS']=''.join(h(v)+'  '+k+'\n' for k,v in sorted(parts.items())).encode()
dest=P('FJCAI2027_C3_RESEARCH_REVIEW.zip')
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for k,b in parts.items():z.writestr(k,b)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None and set(z.namelist())==set(parts) and len(z.namelist())==len(parts)
 for line in z.read('SHA256SUMS').decode().splitlines():
  digest,k=line.split('  ',1);assert h(z.read(k))==digest
 for k,digest in js(A/'manifest.json')['files'].items():assert h(z.read(k))==digest
dest.with_suffix('.zip.sha256').write_text(sha(dest)+'  '+dest.name+'\n',encoding='ascii')
print(len(parts),dest.stat().st_size,sha(dest),nt)


