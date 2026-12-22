from c6_check import *
freeze=P('RESEARCH_FREEZE.md')
archive=P('FJCAI2027_C6_FINAL_RESEARCH_REVIEW.zip')
def commit():
 assert not archive.exists() and not freeze.exists()
 check()
 before=js(A/'guides_before.json')
 assert all(sha(f)==before[str(f)] for f in guides)
 history=js(A/'historical_hashes.json')
 stamp=now()
 text=f"""# RESEARCH FREEZE · C6.1.0

**{title}**

Khóa phạm vi nghiên cứu tại {stamp} UTC. Kiểm toán đạt trong phạm vi nguồn đã lưu, có cảnh báo thống kê phụ. Đây là mốc phiên bản và kiểm tra SHA-256, không đặt thuộc tính chỉ đọc lên các tệp lịch sử.

## Phạm vi được công nhận

- Bản thảo giữ nguyên. Tái dựng LR/HGB có 60 fit, 108 dòng chỉ số và 47/122 ô khớp. Không nhận là mã gốc.
- B4 có 360 tổ hợp chính thức trong benchmark nội bộ, 180 cặp, 12 ablation monthly_ir riêng. Sáu họ, mười phương pháp, sáu đích. Fine-tuning chẩn đoán, pilot và fit lỗi không được cộng vào ma trận.
- C1–C2 phân tích lại kết quả, C3 có 126 cấu hình, C4 có 48 cấu hình validation. C5.1 là kiểm toán thiết kế. C5.2 có 120 fit và 60 cặp, giảm AUC địa lý 30/30, chưa chứng minh churn tương đương. C5.3 có 150 fit và 30 điểm địa lý dùng lại. A giữ nhóm số dư 99,7456% lượt, HGB khi chặn nguồn đạt AUC 0,934991. Không ghép số dư 18 cột với churn 20 cột.
- C6 chỉ tổng hợp và kiểm toán. Không huấn luyện, chấm test, chạy encoder, tạo embedding hoặc thay đổi chính sách.

## Ngoại lệ và giới hạn

Giữ trần 5.000 vòng đã duyệt cho mDeBERTa V2 và 10 probe phục hồi B3.4.1 ở ViDeBERTa/XLM-R. Không xóa các thất bại gốc. Giữ dấu vết giả định RNG và ngoại lệ hậu nghiệm. C6 chỉ đọc riêng bản DOCX được cho phép ngoài thư mục dự án.

Bộ sinh và niên đại biến chưa đủ bằng chứng. Không có xác nhận độc lập, biên tương đương, bảo đảm DP hoặc chi phí ngân hàng thật. Sáu ECE và một Spearman có CI phụ lệch khỏi điểm, không dùng làm bằng chứng xác nhận. Chỉ địa lý có so sánh trực tiếp V1–A trong sáu thuộc tính và phải tách từng pha.

## Bảo toàn

Giữ nguyên DOCX, CSV nguồn, split indices, mã thực nghiệm, giao thức, báo cáo, dự đoán, mô hình, checkpoint và manifest lịch sử. Hồ sơ C6 gồm reports, data, dashboard, figures, audit và manifest.json trong runs/final_research_c6. Bảng audit/historical_hashes.json tại máy ghi {len(history)} dấu vân tay trước và sau C6. SHA-256 của bảng là {sha(A/'historical_hashes.json')}. Bản DOCX có SHA-256 {sha(paper)}. ZIP đánh giá chỉ chứa tổng hợp và chỉ mục. Không tự dọn tệp, sửa kết quả hoặc thay đổi lịch sử.

## Mở lại và phần việc còn lại

Chỉ mở lại nghiên cứu khi có phê duyệt riêng của chủ nhiệm cho câu hỏi, bằng chứng lỗi hoặc nguồn mới, ngân sách và giao thức. Ghi rõ tác động, khóa trước tham số, phân hoạch và tiêu chí dừng, cấp phiên bản và thư mục mới, giữ nguyên mốc này. Đính chính nếu có phải dẫn được tới kết quả bị ảnh hưởng. Không khởi động lại fit do thiếu tệp.

Phase D chờ duyệt. Công việc còn lại gồm kiểm toán tám mô-đun, thiết kế dịch vụ cục bộ, quản lý thực thi, giao diện, kiểm thử, demo, viết luận văn, đối chiếu tiêu chí trường và chuẩn bị bảo vệ. Không có phê duyệt triển khai phần mềm trong C6.
"""
 freeze.write_text(text,encoding='utf8');(H/freeze.name).write_bytes(freeze.read_bytes())
 for f in guides:
  old=read(f);head,body=old.split('\n',1)
  body=re.sub(r'\*\*Dừng chờ duyệt \[kế hoạch C6\].*?Chưa triển khai C6\. ','',body)
  if f.name=='AGENTS.md':
   block="""## C6.1.0 research freeze

Read [RESEARCH_FREEZE.md](RESEARCH_FREEZE.md) first. The approved architecture is an eight-module Modular Pipeline. The instructions below describe historical protocols. Preserve all research artifacts and use [C6](runs/final_research_c6/READ_ME.md) for aggregate evidence. Keep B4, C4 validation, C5.2 outer folds and C5.3 reused results distinct. Never fit, rescore test, run Transformers or create embeddings on startup. Reopening requires explicit approval and a new version. Phase D is a proposal awaiting approval."""
  else:
   block="""## C6.1.0 · Nghiên cứu thực nghiệm đã khóa

Đọc [RESEARCH_FREEZE.md](RESEARCH_FREEZE.md), [báo cáo tiếng Việt](runs/final_research_c6/reports/C6_FINAL_RESEARCH_REPORT.md) và [hồ sơ C6](runs/final_research_c6/READ_ME.md). Giữ Modular Pipeline tám mô-đun. Tách 360 tổ hợp B4 và 12 ablation khỏi validation C4, 120 fit C5.2 và 150 fit mới C5.3. Không cộng lại 30 kết quả địa lý. C5.2–C5.3 là đánh giá nội bộ.

[Đề xuất Phase D](runs/final_research_c6/reports/PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL.md) đang chờ duyệt. Ưu tiên xem 13 JSON tổng hợp và kiểm schema. Không tự chạy phần mềm, huấn luyện, chấm lại test hoặc tạo embedding. Các hướng dẫn thí nghiệm phía dưới là tài liệu lịch sử."""
   if f.name=='THESIS_ROADMAP.md':block+='\n\nCòn lại sau phê duyệt gồm kiểm toán kiến trúc, backend, giao diện, kiểm thử tích hợp, demo, luận văn và bảo vệ.'
  content=head+'\n\n'+block+'\n'+body
  f.write_text(content,encoding='utf-8-sig' if f.read_bytes().startswith(b'\xef\xbb\xbf') else 'utf8')
  assert read(f)==content
 check()
 save(A/'code.csv',[dict(file=f.name,sha256=sha(f)) for f in sorted(P('.').glob('c6_*.py'))])
 dump(A/'audit.json',dict(version='C6.1.0',utc=stamp,status='PASS_WITH_LIMITATIONS',history_entries=len(history),history_index_hash=sha(A/'historical_hashes.json'),paper_cells=122,matched=47,reconstruction_fits=60,reconstruction_metrics=108,B4=360,pairs=180,ablation=12,recovered=10,C3=126,C4=48,C52=120,C53_new=150,C53_reused=30,secondary_flags=7,claims=21,external_validation=False,new_fits=0,test_rescored=False,embeddings_created=False,phase_D=False,guides={str(f):sha(f) for f in guides},freeze_sha256=sha(freeze),checks=['historical manifests and independent before/after SHA comparison','DOCX tables vs saved numeric records','alias reconciliation','paired deltas and 180 source intervals','reuse lineage','split coverage','C4 C5.2 C5.3 source means','transition and cost arithmetic','schema constraints and aggregate parity','links, PNG, SVG, package allowlist']))
 index=H/'READ_ME.md'
 index.write_text("""# Hồ sơ đánh giá cuối C6.1.0

1. Mở [báo cáo tiếng Việt 12 phần](reports/C6_FINAL_RESEARCH_REPORT.md), sau đó xem [bản khóa](RESEARCH_FREEZE.md). Hình đặt đường dẫn tương đối, giữ cấu trúc thư mục sau giải nén.
2. Đối chiếu [122 ô](data/paper_122.csv), [sổ bằng chứng](reports/C6_RESEARCH_EVIDENCE_REGISTRY.md), [ma trận lập luận](data/claims.csv) và [cảnh báo CI phụ](data/interval_flags.csv). Không cộng số hàng của sổ bằng chứng. Mở [khả năng so sánh](data/comparability.csv) trước khi diễn giải chênh lệch.
3. Xem [danh mục JSON](data/dashboard_catalog.csv). Mỗi chủ đề trong dashboard có tệp .schema.json cùng tên. Không sử dụng chỉ số của nhóm khác metric, tập mẫu hoặc scope để tạo điểm chung.
4. [Đề xuất D](reports/PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL.md) chưa triển khai. Không có thao tác tự chạy. Không có bản ghi khách hàng, dự đoán từng dòng, trọng số mô hình, môi trường ảo hoặc thông tin đăng nhập trong gói.
5. Kiểm ZIP bằng Get-FileHash với thuật toán SHA256, đối chiếu tệp .sha256 bên cạnh. manifest.json chứa hash mọi tệp trong gói trừ chính manifest. audit/historical_hashes.json là chỉ mục nội bộ chỉ lưu tại máy.

## Danh mục báo cáo

"""+'\n'.join('- ['+read(f).splitlines()[0].lstrip('# ')+'](reports/'+f.name+')' for f in sorted(L.glob('*.md')))+'\n',encoding='utf8')
 pack()
def pack():
 assert not archive.exists() and sha(freeze)==js(A/'audit.json')['freeze_sha256']
 check()
 save(A/'code.csv',[dict(file=f.name,sha256=sha(f)) for f in sorted(P('.').glob('c6_*.py'))])
 index=H/'READ_ME.md'
 files=sorted([index,H/freeze.name,*L.glob('*.md'),*D.glob('*.csv'),*F.glob('*.png'),*F.glob('*.svg'),*J.glob('*.json'),*[A/f for f in ['audit.json','dataset.json','manuscript.json','code.csv','documents.csv','historical_manifests.csv','guides_before.json']]])
 def rel(p):return p.relative_to(H).as_posix()
 for p in files:
  if p.suffix in ['.csv','.md','.json']:
   assert not re.search(r'(?i)(?:\b[A-Z]:[\\/]|BEGIN PRIVATE KEY|Bearer [a-zA-Z0-9._-]{16,}|[a-z0-9._-]+@[a-z0-9.-]+\.[a-z]{2,})',read(p)),p
  if p.suffix=='.md':
   for m in re.findall(r'\]\(([^)]+)\)',read(p)):assert (p.parent/m).resolve() in [f.resolve() for f in files],(p,m)
 manifest=H/'manifest.json'
 dump(manifest,dict(version='C6.1.0',algorithm='SHA-256',files={rel(f):sha(f) for f in files}));files.append(manifest)
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
  for f in files:z.write(f,rel(f))
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None and z.namelist()==list(map(rel,files))
  for f in files:assert hashlib.sha256(z.read(rel(f))).hexdigest()==sha(f)
 P(str(archive)+'.sha256').write_text(sha(archive)+'  '+archive.name+'\n',encoding='ascii')
 print(len(files),archive.stat().st_size,sha(archive))
if __name__=='__main__':commit()
