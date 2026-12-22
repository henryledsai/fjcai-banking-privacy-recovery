from c52_metrics import *
from PIL import Image
import re
pack=P('FJCAI2027_C5_2_RESEARCH_REVIEW.zip')
docs=[*guides,P('README.md')]
def update():
 for p in docs:
  snap=priv/('before_'+p.name)
  if not snap.exists():shutil.copyfile(p,snap)
  assert sha(snap)==rd(au/'reading.csv').set_index('file').loc[p.name,'sha256']
  t=read(snap);head,rest=t.split('\n',1)
  if p!=docs[-1]:
   rest='\n## C5.1 · Cơ sở thiết kế\n\n'+rest.split('\n\n')[1]+'\n\n## C4 ·'+rest.split('## C4 ·',1)[1]
  else:rest=rest.replace('## C1–C2 · Đã hoàn thành, dừng chờ đánh giá','## C1–C2 · Đã hoàn thành')
  s=f"""
## C5.2 · Hoàn tất đánh giá độ bền nội bộ

[Báo cáo C5.2]({rep.as_posix()}/C5_2_INTERNAL_ROBUSTNESS_REPORT.md) so sánh V1 Full 26 trường và Candidate A 20 trường. Giữ tám mô-đun. Đã loại hợp 38.990 dòng test lịch sử, dùng 41.010 dòng trong 3 × 5 fold, 120 fit LR/HGB riêng, 60 cặp. [Kiểm toán]({rep.as_posix()}/C5_2_STATISTICAL_AUDIT.md) gồm 2.000 bootstrap theo dòng. Không cộng vào 360 tổ hợp chính hay 12 ablation.

AUC địa lý giảm ở cả 30 cặp. CI 95% của Δ AUC churn hồi cứu chứa 0 cho cả hai mô hình. Chưa chứng minh tương đương. Chi phí phụ thuộc ngưỡng và tỷ lệ FN/FP. Đây là đánh giá nội bộ trên dữ liệu từng dùng để phát triển. Chưa có xác nhận độc lập.

**Dừng chờ đánh giá.** [Đề xuất C5.3]({rep.as_posix()}/C5_3_RESIDUAL_PRIVACY_EXECUTION_PROPOSAL.md) chưa được triển khai. Không tự chạy lại thực nghiệm, thay đổi V1 hoặc Candidate A. Xem [hướng dẫn hồ sơ]({root.as_posix()}/READ_ME.md).
"""
  new=head+'\n'+s+rest
  assert sha(p)==sha(snap) or read(p)==new
  if sha(p)==sha(snap):p.write_text(new,encoding='utf-8-sig' if snap.read_bytes().startswith(b'\xef\xbb\xbf') else 'utf8')
  assert read(p)==new
def finish():
 before=js(au/'history.json')
 if not (priv/'before_README.md').exists():verify()
 cv=table('convergence');z=rd(au/'replay.csv')
 assert len(cv)==cv.id.nunique()==120 and cv.passed.all() and set(cv.id)==set(map(name,grid))
 assert z.groupby('part').rows.sum().to_dict()=={'inner':984240,'outer':984240} and z.exact.all()
 assert len(table('metrics_120'))==120 and len(table('paired_comparisons_60'))==60
 assert len(table('operational_cost'))==300 and len(table('decision_transitions'))==360
 assert len(table('bootstrap_intervals'))==24 and table('bootstrap_intervals').valid.eq(2000).all()
 assert len(list(rep.glob('*.md')))==8
 for i in range(1,16):
  with Image.open(fig/f'{i:02}.png') as im:
   assert min(im.info['dpi'])>299.9
   im.verify()
  assert h.ET.parse(fig/f'{i:02}.svg').getroot().tag.endswith('svg')
 (root/'READ_ME.md').write_text("""# C5.2 · Hướng dẫn đọc hồ sơ

1. Bắt đầu với [kết luận](reports/C5_2_INTERNAL_ROBUSTNESS_REPORT.md), [giới hạn](reports/C5_2_LIMITATIONS.md) và [giao thức đã khóa](reports/C5_2_INTERNAL_ROBUSTNESS_PROTOCOL.md). Giá trị chênh lệch luôn bằng V2 trừ V1. Địa lý giảm là hướng mong muốn, churn tăng là hướng mong muốn.
2. Đối chiếu [CI](data/bootstrap_intervals.csv), [đánh đổi](reports/C5_2_PRIVACY_UTILITY_REPORT.md), [ngưỡng](reports/C5_2_THRESHOLD_AND_DECISION_REPORT.md) và [chi phí](reports/C5_2_OPERATIONAL_COST_REPORT.md). Hình 01–04 biểu diễn AUC và hiệu, 05–08 biểu diễn đánh đổi và bất định, 09–12 biểu diễn lỗi, quyết định và chi phí, 13–15 biểu diễn hiệu chuẩn, ROC và PR. Mỗi số có PNG 300 dpi và SVG.
3. metrics_120 ghi một dòng mỗi fit. metrics_long tách phần inner và outer cùng chính sách A riêng và B cố định V1. paired_comparisons_60 ghi chênh lệch theo cặp. fold_summary có cả hai tọa độ Pareto lặp cho hai nhiệm vụ, chỉ đếm một lần mỗi mô hình × lần × fold. mean_metrics lấy trung bình từng fold kể cả số đếm. transitions_mean và cost_summary cộng năm fold trước khi trung bình ba lần. NA trong calibration chỉ khoảng trống. Chi phí trong bootstrap_intervals theo 1.000 dòng.
4. Xem [kiểm toán](reports/C5_2_STATISTICAL_AUDIT.md), audit/audit.json, protocol/locked_protocol.json và SHA256SUMS.txt. Dùng Get-FileHash với SHA256 đối chiếu ZIP với tệp .sha256 bên cạnh. Sau giải nén có thể đối chiếu từng tệp với SHA256SUMS.txt. Không có dữ liệu từng dòng hoặc pipeline trong gói.
5. [C5.3](reports/C5_3_RESIDUAL_PRIVACY_EXECUTION_PROPOSAL.md) chỉ là đề xuất.
""",encoding='utf8')
 for p in [*rep.glob('*.md'),root/'READ_ME.md']:
  for q in re.findall(r'\]\(([^)]+)\)',read(p)):assert (p.parent/q).is_file(),q
 update()
 for f,v in before.items():assert sha(priv/'before_README.md' if f=='README.md' else f)==v,f
 assert sha(lk)==read(prot/'locked_protocol.sha256')
 save(au/'code.csv',[dict(file=p.name,sha256=sha(p)) for p in sorted(P('.').glob('c52_*.py'))])
 dump(au/'audit.json',dict(phase='C5.2',status='PASS',type='Internal Robustness Evaluation',independent_confirmation=False,locked=js(lk)['utc'],first_fit=cv.start.min(),last_outer=cv.end.max(),lock_sha256=sha(lk),rows=80000,excluded=38990,eligible=41010,test_overlap=0,outer_folds=15,train=24606,inner=8202,outer=8202,fit=120,paired=60,converged=120,probabilities_each_part=984240,exact_replay=1968480,schemas=[26,20],bootstrap=js(au/'bootstrap.json'),prior_reference_hashes=len(before),readme_snapshot=before['README.md'],history_preserved=[360,12,108,126,48],guides_after={p.name:sha(p) for p in docs},checks=['source SHA256','split coverage and stratification','no historical test overlap','synthetic unseen names','forbidden field mutations','RNG and exact projection','train median and categories','threshold order and BA','aligned labels, indices and probabilities','metric recomputation','decision decomposition','cost arithmetic','weighted vs repeated row bootstrap','quantile interpolation','PNG DPI and SVG XML'],c53_executed=False))
 files=[root/'READ_ME.md',root/'progress.json',*rep.glob('*.md'),*out.glob('*.csv'),*fig.glob('*.png'),*fig.glob('*.svg'),lk,prot/'locked_protocol.sha256',*[au/k for k in ['audit.json','bootstrap.json','splits.csv','reading.csv','replay.csv','code.csv']]]
 def rel(p):return p.relative_to(root).as_posix()
 files=sorted(files)
 for p in files:
  assert 'private' not in p.parts
  if p.suffix=='.csv':
   a=rd(p);assert len(a)<=2400 and not set(a)&{'row_index','id_customer','full_name','address','origin_province','exit','password','access_token'}
 checks=root/'SHA256SUMS.txt'
 checks.write_text(''.join(sha(p)+'  '+rel(p)+'\n' for p in files),encoding='utf8')
 files.append(checks)
 manifest=au/'manifest.json'
 dump(manifest,dict(files={rel(p):sha(p) for p in sorted(root.rglob('*')) if p.is_file() and p!=manifest},packaged=list(map(rel,files))))
 for f,v in js(manifest)['files'].items():assert sha(root/f)==v
 with zipfile.ZipFile(pack,'x',zipfile.ZIP_DEFLATED) as bundle:
  for p in files:bundle.write(p,rel(p))
 with zipfile.ZipFile(pack) as bundle:
  assert bundle.testzip() is None and bundle.namelist()==list(map(rel,files))
  for p in files:assert hashlib.sha256(bundle.read(rel(p))).hexdigest()==sha(p)
 P(str(pack)+'.sha256').write_text(sha(pack)+'  '+pack.name+'\n',encoding='ascii')
 print(len(files),len(js(manifest)['files']),pack.stat().st_size,sha(pack))
if __name__=='__main__':finish()
