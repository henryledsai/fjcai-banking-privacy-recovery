from c53_extra import *
from PIL import Image
import re
zip53=P('FJCAI2027_C5_3_RESEARCH_REVIEW.zip')
def guide():
 for f in [*guides,P('README.md')]:
  snap=local/('before_'+f.name)
  if not snap.exists():shutil.copyfile(f,snap)
  assert sha(snap)==js(au/'audit.json')['guides_after'][f.name]
  head,b=read(snap).split('\n',1)
  b=re.sub(r'\*\*Dừng chờ đánh giá\.\*\* \[Đề xuất C5.3\].*?chưa được triển khai\. ','',b)
  text=head+f"""

## C5.3 · Hoàn tất đánh giá rủi ro trên sáu thuộc tính

[Báo cáo]({reports.as_posix()}/C5_3_RESIDUAL_PRIVACY_REPORT.md) và [kiểm toán]({reports.as_posix()}/C5_3_STATISTICAL_AUDIT.md) ghi 150 fit mới, dùng lại 30 kết quả địa lý V2 của C5.2. Không cộng vào B4. Giữ Modular Pipeline tám mô-đun và Candidate A nguyên trạng.

A giữ nhóm số dư ở 99,746% lượt đánh giá. Khi chặn nguồn và tỷ số, AUC nhóm số dư vẫn đạt 0,931–0,935 trên 18 cột. Không ghép với churn 20 cột. Còn tín hiệu tuổi, nghề và địa lý. Giới có AUC gần 0,5. Mã hôn nhân chịu ảnh hưởng lớp đa số. Chỉ địa lý có đối chứng V1–V2 ghép cặp trong C5.2. Đây là nghiên cứu nội bộ.

**Dừng chờ duyệt [kế hoạch C6]({reports.as_posix()}/C6_FINAL_RESEARCH_SYNTHESIS_PLAN.md).** Chưa triển khai C6. Giữ nguyên các kết quả cũ, không tự huấn luyện lại. [Hồ sơ C5.3]({home.as_posix()}/READ_ME.md).
"""+b
  assert sha(f)==sha(snap) or read(f)==text
  if sha(f)==sha(snap):f.write_text(text,encoding='utf-8-sig' if snap.read_bytes().startswith(b'\xef\xbb\xbf') else 'utf8')
  assert read(f)==text
def final53():
 check53()
 assert len(list(reports.glob('*.md')))==9
 log=get53('fit_audit');replay=rd(audit/'replay.csv')
 assert len(log)==log.id.nunique()==150 and set(log.id)==set(map(name,grid53))
 assert len(list(local.glob('*/start.json')))==150 and not list(local.glob('*/failed.json'))
 assert js(home/'progress.json')['done']==150 and replay.exact.all()
 for part,g in replay.groupby('part'):assert g.n.sum()==1230300 and g['values'].sum()==4921200
 assert len(replay)==300 and len(get53('proxy'))==2400 and not get53('proxy').deterministic.any()
 f=get53('fold_metrics');c=get53('class_metrics');cm=get53('confusion_matrices');keys=['repeat','fold','task','method','part']
 assert len(f)==900 and cm.groupby(keys)['count'].sum().eq(8202).all()
 a=f.set_index(keys).sort_index()
 near(cm[cm.actual==cm.predicted].groupby(keys)['count'].sum()/8202,a.accuracy)
 near(c.groupby(keys).recall.mean(),a.balanced_accuracy)
 assert c.groupby(keys).support.sum().eq(8202).all() and c.groupby(keys).predicted.sum().eq(8202).all()
 ci=get53('bootstrap_intervals')
 assert len(ci)==len(rd(audit/'ci_raw.csv'))+len(rd(audit/'extra.csv')) and ci.valid.eq(2000).all() and (ci.lo<=ci.hi).all()
 z={}
 for i,j in series53:
  with np.load(local/f'bootstrap_{i}_{j}.npz') as b:
   for k in b:z[k]=z.get(k,0)+b[k]/15
 for r in rd(audit/'ci_raw.csv').itertuples():
  u=z['|'.join([r.task,r.method,r.metric])]
  if r.reference!='none':u=u-z['|'.join([r.task,r.reference,r.metric])]
  vals=np.sort(u)
  for q,v in zip([.025,.975],[r.lo,r.hi]):
   x=q*1999;l=int(x);near(v,vals[l]+(vals[l+1]-vals[l])*(x-l))
 d=dataset();dr=get53('direct_balance')
 for i,j in series53:
  tr,va,te=idx(i,j);raw=d.balance.loc[te].to_numpy();med=np.median(d.balance.loc[tr])
  noisy=raw*(1+np.random.default_rng([41+i,0]).normal(0,.01,80000)[te]);e=np.abs(noisy-raw)
  row=dr[(dr.repeat==i)&(dr.fold==j)].iloc[0]
  for u,v in [(sm.mean_absolute_error(raw,noisy),row.mae),(sm.mean_squared_error(raw,noisy)**.5,row.rmse),(np.median(e),row.median_ae),(sm.mean_absolute_percentage_error(raw,noisy),row.mean_relative),(sm.accuracy_score(raw>=med,noisy>=med),row.retained),(pd.Series(raw).corr(pd.Series(noisy),method='spearman'),row.spearman)]:near(u,v)
  assert int(row.n_up+row.n_down)==np.sum((raw>=med)!=(noisy>=med))
 for i in range(1,15):
  with Image.open(figs/f'{i:02}.png') as im:
   assert min(im.info['dpi'])>299.9;im.verify()
  assert h.ET.parse(figs/f'{i:02}.svg').getroot().tag.endswith('svg')
 guide()
 check53()
 save(audit/'code.csv',[dict(file=f.name,sha256=sha(f)) for f in sorted(P('.').glob('c53_*.py'))])
 dump(audit/'audit.json',dict(phase='C5.3',status='PASS',lock_sha256=sha(lock53),locked=js(lock53)['timestamp'],first=log.start.min(),last=log.end.max(),dataset=sha(pr.DATASET),prior_manifest_sha256=sha(au/'manifest.json'),prior_hash_entries=len(js(audit/'before.json')),preserved_B4=360,ablation=12,historical_test_overlap=0,eligible=41010,splits=15,train=24606,inner=8202,outer=8202,new_fits=150,converged=150,reused_geographic=30,probability_rows_each=1230300,probability_values_each=4921200,replayed_exact=9842400,proxy_tables=2400,unknown_sources=policy.UNKNOWN,bootstrap=js(audit/'bootstrap.json'),intervals=len(ci),checks=['split order and class support','schema mutations and projection','seed-field noise','train preprocessing','threshold and probability replay','rank and classification metrics','class and confusion reconciliation','direct exposure','bootstrap percentiles','geographic C5.2 point and CI','historical hashes','PNG and SVG'],independent_confirmation=False,C6=False,guides={f.name:sha(f) for f in [*guides,P('README.md')]}))
 index=home/'READ_ME.md'
 index.write_text("""# Hồ sơ C5.3 · Hướng dẫn đọc

1. Mở [báo cáo chính](reports/C5_3_RESIDUAL_PRIVACY_REPORT.md) và [giao thức](reports/C5_3_RESIDUAL_PRIVACY_PROTOCOL.md). Ảnh 01–08 trình bày điểm xếp hạng và phân loại, 09–11 phân tích số dư, 12–14 cho CI, fold và baseline. Mỗi hình có PNG 300 DPI và SVG.
2. data/primary.csv chứa điểm chính 15 fold ngoài. fold_metrics.csv tách inner và outer, bao gồm LR, HGB và ba đối chứng. class_metrics và confusion_matrices ghi theo lớp. Mã nghề đọc theo class_summary. calibration ghi NA ở khoảng trống. Các cột không áp dụng cho nhiệm vụ ghi NA.
3. fold_statistics, repetition_summary, repeat_statistics ghi thống kê riêng theo nhiệm vụ và metric. bootstrap_intervals ghi CI 95% biên. reference = none cho điểm tuyệt đối, còn lại là hiệu so với đối chứng. Với direct, method A chỉ bản phát hành, không có fit. Khoảng cách và phân bố sai lệch nằm trong distance và relative_error. Tỷ lệ ở thang 0–1 trừ cột ghi pct.
4. Xem [kiểm toán](reports/C5_3_STATISTICAL_AUDIT.md), [ma trận tương thích](data/comparability.csv), audit/audit.json và protocol/locked_protocol.json. Hash của mọi thành phần chia sẻ trừ chính tệp kê nằm trong manifest.json. Kiểm ZIP bằng Get-FileHash với SHA256 và đối chiếu tệp .sha256 đi kèm. Mô hình, chỉ mục, dữ liệu và dự đoán từng dòng nằm ngoài gói.
5. [Kế hoạch C6](reports/C6_FINAL_RESEARCH_SYNTHESIS_PLAN.md) đang chờ duyệt.
""",encoding='utf8')
 for p in [*reports.glob('*.md'),index]:
  for q in re.findall(r'\]\(([^)]+)\)',read(p)):assert (p.parent/q).is_file(),q
 files=[index,home/'progress.json',lock53,protocol/'locked_protocol.sha256',*reports.glob('*.md'),*data.glob('*.csv'),*figs.glob('*.svg'),*figs.glob('*.png'),*[audit/k for k in ['audit.json','code.csv','bootstrap.json','splits.csv','replay.csv','gate.json','documents.csv']]]
 def path(p):return p.relative_to(home).as_posix()
 for p in files:
  assert 'private' not in p.parts
  if p.suffix=='.csv':assert not set(rd(p))&{'row_index','customer_id','full_name','address','exit','origin_province','password','token','phone'}
 package=home/'manifest.json';dump(package,dict(files={path(p):sha(p) for p in files}));files.append(package)
 manifest=audit/'manifest.json'
 dump(manifest,dict(files={path(p):sha(p) for p in sorted(home.rglob('*')) if p.is_file() and p!=manifest},included=list(map(path,files))))
 for f,v in js(manifest)['files'].items():assert sha(home/f)==v
 with zipfile.ZipFile(zip53,'x',zipfile.ZIP_DEFLATED) as zf:
  for p in sorted(files):zf.write(p,path(p))
 with zipfile.ZipFile(zip53) as zf:
  assert zf.testzip() is None and set(zf.namelist())==set(map(path,files))
  for p in files:assert hashlib.sha256(zf.read(path(p))).hexdigest()==sha(p)
 P(str(zip53)+'.sha256').write_text(sha(zip53)+'  '+zip53.name+'\n',encoding='ascii')
 print(len(files),len(ci),len(js(manifest)['files']),sha(zip53))
if __name__=='__main__':final53()
