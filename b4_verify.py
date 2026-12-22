from b4_dashboard import *
import statistics as st,posixpath
from PIL import Image
from b4_report import files
import sys
assert sys.flags.optimize==0
guides=[P('README.md'),P('THESIS_ROADMAP.md'),P('PROJECT_SCOPE.md')]
docs=guides+[Z/'FINAL_RECONSTRUCTION.md']
for r in su.itertuples():
 a=x[(x.target==r.target)&(x.method==r.method)&(x.condition==r.condition)]
 v=a.score.tolist();assert len(v)==3 and set(a.seed)==set(seeds)
 near([r.mean,r.std,r.min,r.max],[st.mean(v),st.stdev(v),min(v),max(v)])
for r in ps.itertuples():
 a=q[(q.target==r.target)&(q.method==r.method)]
 v=(a.Full-a.Raw).tolist()
 near([r.mean_delta,r.sd_delta,r.min_delta,r.max_delta],[st.mean(v),st.stdev(v),min(v),max(v)])
 assert sum(a.upper<0)==r.negative_ci and sum(a.lower>0)==r.positive_ci
assert set(x[K].itertuples(index=False,name=None))==set(itertools.product(targets,methods,conditions,seeds)) and len(x)==360
assert len(q)==180 and not q.duplicated(kp).any() and (q.upper<0).sum()==69 and (q.lower>0).sum()==0
for k in 'source_phase source_file protocol_version protocol feature_schema target_definition primary_metric artifact audit_status'.split():assert x[k].notna().all()
for p in set(x.artifact)|set(x.protocol):assert P(p).is_file()
for i,d in enumerate(paths):
 for tab,c,fn in [(x,'source_file',mf[i]),(q,'source_ci',pf[i])]:
  p=d/(fn+'.csv')
  orig=rd(p);sub=tab[tab[c]==p.as_posix()]
  assert len(sub)==len(orig)
  for r in sub.itertuples():
   rr=orig.iloc[r.source_line-2]
   assert (r.target,r.method,r.seed)==(who(i,rr)[0],who(i,rr)[-1],rr.seed)
   if c=='source_file':
    assert rr.condition.title()==r.condition
    near(r.score,rr[r.primary_metric])
   else:
    near([r.delta,r.lower,r.upper],rr[['delta_auc','lower_95','upper_95'] if i<3 else ['delta','lower','upper']].astype(float))
for k,s in js(D/'schema.json')['$defs'].items():check(js(D/(k+'.json')),s)
caps=rd(O/'figures/captions.csv')
assert len(caps)==31
for r in caps.itertuples():
 for ext in ['svg','png']:
  p=O/'figures'/ext/(r.figure+'.'+ext)
  assert sha(p)==getattr(r,ext+'_sha256')
  if ext=='png':
   with Image.open(p) as im:im.load();assert min(im.info['dpi'])>=299
  else:ET.parse(p)
for f in files:assert (L/f).is_file()
evidence=[]
for i,d in enumerate(paths):
 for fn,k in [(mf[i],'score'),(pf[i],'paired CI')]:
  p=d/(fn+'.csv');evidence.append([phases[i],k,p.as_posix(),len(rd(p)),sha(p)])
for p in [paper,Z/'metrics.csv',Z/'paper_comparison.csv',Z/'split_indices.csv',H/'baselines.csv',H/'per_class_metrics.csv',W/'per_class_metrics.csv',W/'protocol_versions.csv',U/'computational_cost.csv',R/'multi_attribute_b1_1/proxy_audit.csv',R/'extended_attribute_b3_1/local_purity_train.csv',*H.glob('*12.csv'),H/'paired_ablation_raw_full_6.csv',*map(P,['MULTI_ATTRIBUTE_B1_AUDIT.md','MULTI_ATTRIBUTE_PROXY_AUDIT.md','EXTENDED_ATTRIBUTE_LEAKAGE_AUDIT.md','MULTI_ATTRIBUTE_B1_1_REPORT.md'])]:
 evidence.append(['reference',p.stem,p.as_posix(),len(rd(p)) if p.suffix=='.csv' else None,sha(p)])
for d in [M,A,S,D,L,O/'figures']:
 for p in sorted(d.glob('*.*')):evidence.append(['B4',p.stem,p.as_posix(),len(rd(p)) if p.suffix=='.csv' else None,sha(p)])
save(I/'evidence_index.csv',pd.DataFrame(evidence,columns=['phase','evidence','workspace_path','records','sha256']))
src=rd(I/'source_integrity.csv')
src['after_sha256']=src.path.map(sha)
src['unchanged']=src.sha256==src.after_sha256
assert set(src.loc[~src.unchanged,'path'])==set(p.name for p in guides)
save(I/'source_integrity.csv',src)
dump(I/'audit.json',dict(phase='B4',matrix='passed',targets=6,methods=10,families=6,seeds=seeds,conditions=conditions,official=360,unique_keys=360,condition_groups=120,pairs=180,paired_groups=60,ci_negative=69,ci_contains_zero=111,ci_positive=0,historical_ci_source_checked=90,ci_quantiles_rechecked=90,recovered=10,recovery_pairs=9,tabular_geo_iterations_unrecorded=12,ablation=12,ablation_contrasts=12,ablation_raw_full=6,ablation_ci_rechecked=18,mean_sd_range_rechecked=True,docx_cells=122,printed_matches=47,discrepancy='README Raw table VII matches 5/6, LR 42 differs. Guidance corrected.',sources_checked=len(src),prior_hash_matches=int((src.match_prior=='yes').sum()),changed_guidance=[p.name for p in guides],other_source_changes=0,figures_per_format=len(caps),dashboard_schema='1.0.0, local checks for emitted schema constraints and CSV parity',phase_c_executed=False,model_execution=False))
def members():return sorted(p for p in O.rglob('*') if p.is_file() and p!=I/'manifest.json')
dump(I/'manifest.json',dict(algorithm='SHA-256',base='multi_attribute_b4_final',files={p.relative_to(O).as_posix():sha(p) for p in members()}))
data={p.relative_to(O).as_posix():p.read_bytes() for p in members()+[I/'manifest.json']}
link=re.compile(r'\[([^\]\n]+)\]\(([^)\n]+)\)')
for p in docs+list(O.rglob('*.md')):
 s=p.read_text(encoding='utf-8-sig')
 for label,v in link.findall(s):
  if not v.startswith('http'):assert (p.parent/v.split('#')[0]).exists(),(p,v)
 if p in docs:
  def portable(m):
   title,v=m.groups()
   if v.startswith('http'):return m[0]
   path=(p.parent/v).resolve()
   if path.is_relative_to(O.resolve()):return f'[{title}]({path.relative_to(O.resolve()).as_posix()})'
   if path in [d.resolve() for d in docs]:return f'[{title}]({path.name})'
   return title+' ('+chr(96)+v+chr(96)+')'
  data[p.name]=link.sub(portable,s).encode('utf8')
data['REVIEW.md']=("""# Gói đánh giá B4

Bắt đầu tại [báo cáo tổng hợp](reports/B4_FINAL_RESEARCH_REPORT.md). Xem [bằng chứng](audit/evidence_index.csv) và [kiểm toán](audit/audit.json). Các cột nguồn chỉ đến workspace gốc. Bốn bản tài liệu ở thư mục gốc chuyển liên kết nội bộ theo bố cục ZIP và hiển thị đường dẫn văn bản cho những tệp không đóng gói. Khi số liệu lịch sử khác nhau, xem [đối chiếu DOCX](reports/B4_PAPER_VS_THESIS_COMPARISON.md).

SHA256SUMS bao phủ mọi thành phần khác, kể cả audit/manifest.json. Manifest bên trong chỉ bao phủ cây kết quả B4 trừ chính nó. Không kèm tệp nguồn cấp khách hàng.
""").encode('utf8')
for k,b in data.items():
 assert P(k).suffix in ['.csv','.json','.md','.png','.svg']
 if k.endswith('.md'):
  for label,v in link.findall(b.decode('utf-8-sig')):
   if not v.startswith('http'):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),v)) in data,(k,v)
 if not k.endswith('.png'):assert not re.search(rb'hf_[A-Za-z0-9]{20,}|[A-Za-z]:[\\/]Users[\\/]|-----BEGIN .*PRIVATE KEY',b),k
h=lambda b:hashlib.sha256(b).hexdigest()
data['SHA256SUMS']=''.join(h(b)+'  '+k+'\n' for k,b in sorted(data.items())).encode()
dest=P('FJCAI2027_B4_RESEARCH_REVIEW.zip')
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for k,b in data.items():z.writestr(k,b)
with zipfile.ZipFile(dest) as z:
 assert not z.testzip() and set(z.namelist())==set(data) and len(z.namelist())==len(data)
 for line in z.read('SHA256SUMS').decode().splitlines():
  dig,key=line.split('  ',1);assert h(z.read(key))==dig
 for k,dig in json.loads(z.read('audit/manifest.json'))['files'].items():assert h(z.read(k))==dig
print(len(data),dest.stat().st_size,sha(dest))

