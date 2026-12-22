from pathlib import Path
import json,pandas as pd
D=Path('runs/mdeberta_prepare_42')
def js(f):return json.loads(f.read_bytes())
x=js(D/'run.json')
m=js(D/'model.json')
l=js(D/'locked.json')
config=js(D/'model/config.json')
a=pd.read_csv(D/'lengths.csv')
s='\n'.join(f"| {r.seed} | {r.condition} | {r.total} | {r.mean:.2f} | {r.p95} | {r.p99} | {r.maximum} | {r.distinct} |" for r in a.itertuples())
t='\n'.join(f"| {r['condition']} | {' × '.join(map(str,r['shape']))} | {r['seconds']:.4f} | {r['peak_mib']:.1f} | {r['reserved_mib']:.1f} | {r['pad_error']:.2g} |" for r in m['costs'])
report=f"""# mDeBERTa-v3 Base • Kiểm chứng kỹ thuật trước thực nghiệm

**Đạt.** Đã khóa [giao thức](MDEBERTA_FROZEN_PROBE_PROTOCOL.md) lúc {l['timestamp']}. [Manifest](runs/mdeberta_prepare_42/locked.json) ghi SHA-256 mã nguồn, ID theo seed và giao thức. Không chấm test trong bước này.

## Nguồn và môi trường

[microsoft/mdeberta-v3-base](https://huggingface.co/microsoft/mdeberta-v3-base/tree/{x['revision']}) tại `{x['revision']}`. [Model card](runs/mdeberta_prepare_42/model/README.md) và metadata ghi MIT. Đây là mDeBERTa-v3 đa ngôn ngữ của Microsoft tiền huấn luyện trên CC100. Khác với DeBERTa-v3 tiếng Anh và ViDeBERTa của Fsoft-AIC, bản này sử dụng bộ từ vựng SentencePiece đa ngôn ngữ riêng. [Metadata](runs/mdeberta_prepare_42/source.json) và Git blob hoặc SHA-256 LFS được đối chiếu khi tải. SHA-256 pytorch_model.bin là `{m['sha256']['pytorch_model.bin']}`. Không nạp tệp generator riêng.

AutoModel dùng {m['architecture']} theo cấu hình {config['model_type']} của Transformers với attention tương đối p2c và c2p. Tên lớp V2 phản ánh cách triển khai kiến trúc của Transformers. Kiểm tra trực tiếp cho {m['parameters']:,} tham số backbone, gồm {m['embedding']:,} trong embeddings và {m['encoder']:,} trong encoder. Tệp gốc lưu {m['stored']:,} phần tử tensor kể cả các thành phần không dùng. Có {config['num_hidden_layers']} tầng, {config['num_attention_heads']} đầu attention, chiều ẩn {config['hidden_size']}, FFN {config['intermediate_size']}. Đối chiếu từng tham số backbone với checkpoint gốc. Không tạo pooler hay classifier. Nạp cục bộ, weights_only=True và trust_remote_code=False.

Windows 11, Python 3.12, Transformers {m['transformers']}, PyTorch {m['torch']}, CUDA {m['cuda']}, {m['gpu']}. Trước chạy còn khoảng 67,37 GiB ổ D, 3,88 GiB RAM, 3.457 MiB VRAM. .venv-mdeberta có SentencePiece 0.2.3 riêng, đọc lại các gói từ .venv-videberta và .venv-phobert mà không thay đổi hai môi trường này.

## Mã hóa đủ 80.000 dòng mỗi điều kiện

{x['tokenizer']} với {x['special']}. SentencePiece có {x['vocab']:,} mục và {x['with_added']:,} kể cả token thêm, ma trận embedding có {config['vocab_size']:,} hàng. Trần kiến trúc {config['max_position_embeddings']} token, trần thí nghiệm 256. AutoTokenizer use_fast=False đối chiếu toàn bộ ID từng giá trị với spm.model gốc. V2 giữ repr cho số thực, giữ văn bản nguyên bản và mã hex, không phân đoạn từ. CLS đầu chuỗi và SEP sau mỗi trường.

| Seed | Điều kiện | Tổng token | Mean | P95 | P99 | Max | Chuỗi phân biệt |
|---|---|---:|---:|---:|---:|---:|---:|
{s}

Tổng tính cả marker trước padding. UNK, vượt trần và cắt chuỗi đều bằng 0. Không phát hiện giảm số giá trị phân biệt theo trường từ nguồn qua văn bản tới ID. [Thống kê 156 trường theo seed và điều kiện](runs/mdeberta_prepare_42/fields.csv) và [độ dài](runs/mdeberta_prepare_42/lengths.csv). Kiểm tra này không khẳng định bảo toàn mọi khác biệt ngữ nghĩa ngoài benchmark. Mô tả trong run.json và locked.json đã đối chiếu với [adapter](mdeberta_data.py) và smoke. Cấu hình thực thi là `{l['serialization']}`.

## Smoke seed 42

16 dòng đầu mỗi điều kiện, eval, inference_mode, FP32 CUDA. Cùng forward lấy First và Mean. Kiểm tra mask, 26 SEP, padding phải, tính hữu hạn, Mean theo từng dòng và alignment với ID gốc. Kết quả lặp lại cùng batch trùng tuyệt đối. [Smoke ban đầu](runs/mdeberta_smoke_42/smoke.err) không đạt allclose từng phần tử toàn bộ hidden state khi so dòng ngắn nhất bỏ đệm với batch ở atol và rtol 1e−4. Trước fit, tách kiểm tra ngữ nghĩa mask và sai số số học. Thay toàn bộ ID bị che ở cùng kích thước không làm thay đổi bất kỳ vị trí nội dung nào. Đối chứng CPU FP64 cho sai lệch tối đa {max(r['fp64_pad_error'] for r in m['costs']):.3g}. Trong FP32, sai lệch L2 tương đối toàn bộ hidden state tối đa {max(r['relative_error'] for r in m['costs']):.3g}. Hai vector đầu vào LR đều đạt allclose ban đầu, sai lệch tuyệt đối tối đa {max(max(r['pool_error']) for r in m['costs']):.3g}. Chênh lệch phù hợp với làm tròn khi thay đổi kích thước phép toán. Dùng cùng FP32 và batch 16 cho thí nghiệm. Kiểm tra alignment cùng batch vẫn yêu cầu <1e−5. Bảng sau báo sai lệch lớn nhất toàn hidden state khi thay đổi kích thước batch.

| Điều kiện | Shape | Giây | Cấp phát MiB | Dự trữ MiB | Sai số padding tối đa |
|---|---|---:|---:|---:|---:|
{t}

Đỉnh working set smoke {m['peak_ram_mib']:.1f} MiB. Thời gian từng batch có thể gồm khởi động CUDA. Chọn batch 16 theo giao thức. SHA-256 backbone trước và sau là `{m['backbone']}`. [Kết quả smoke](runs/mdeberta_smoke_42/run.json).
"""
with open('MDEBERTA_TECHNICAL_VALIDATION.md','x',encoding='utf8') as f:f.write(report)


