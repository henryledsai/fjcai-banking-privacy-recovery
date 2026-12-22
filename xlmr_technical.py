from pathlib import Path
import json,pandas as pd
D=Path('runs/xlmr_prepare_42')
def js(f):return json.loads(f.read_bytes())
x=js(D/'run.json')
m=js(D/'model.json')
l=js(D/'locked.json')
config=js(D/'model/config.json')
a=pd.read_csv(D/'lengths.csv')
s='\n'.join(f"| {r.seed} | {r.condition} | {r.total} | {r.mean:.2f} | {r.p95} | {r.p99} | {r.maximum} | {r.distinct} |" for r in a.itertuples())
t='\n'.join(f"| {r['condition']} | {' × '.join(map(str,r['shape']))} | {r['seconds']:.4f} | {r['peak_mib']:.1f} | {r['reserved_mib']:.1f} | {r['pad_error']:.2g} |" for r in m['costs'])
report=f"""# XLM-R Base • Kiểm chứng kỹ thuật trước thực nghiệm

**Đạt.** Đã khóa [giao thức](XLMR_FROZEN_PROBE_PROTOCOL.md) lúc {l['timestamp']}. [Manifest](runs/xlmr_prepare_42/locked.json) ghi SHA-256 mã nguồn, ID theo seed và giao thức. Không chấm test trong bước này.

## Nguồn và môi trường

[FacebookAI/xlm-roberta-base](https://huggingface.co/FacebookAI/xlm-roberta-base/tree/{x['revision']}) tại `{x['revision']}`. [Model card](runs/xlmr_prepare_42/model/README.md) do Hugging Face viết ghi MIT và tiền huấn luyện trên 100 ngôn ngữ. Dùng encoder đa ngôn ngữ để kiểm tra biểu diễn văn bản tiếng Việt xen số, ngày và mã ngẫu nhiên. [Metadata](runs/xlmr_prepare_42/source.json) và Git blob hoặc SHA-256 LFS được đối chiếu khi tải. SHA-256 model.safetensors là `{m['sha256']['model.safetensors']}`.

Cấu hình {config['architectures'][0]} có {m['stored']:,} phần tử tham số lưu trong safetensors tính một lần cho trọng số dùng chung. AutoModel nạp {m['architecture']} với {m['parameters']:,} tham số thực, {config['num_hidden_layers']} tầng, {config['num_attention_heads']} head attention, chiều ẩn {config['hidden_size']}, FFN {config['intermediate_size']}, từ vựng {config['vocab_size']:,}. Bỏ MLM head, không tạo pooler hay classifier. Mỗi tham số backbone đã so bằng từng phần tử với safetensors. Chỉ nạp cục bộ, trust_remote_code=False.

Windows 11, Python 3.12, Transformers {m['transformers']}, PyTorch {m['torch']}, CUDA {m['cuda']}, {m['gpu']}. Khi khảo sát còn khoảng 71,24 GiB ổ D, 3,39 GiB RAM và 3.618 MiB VRAM. Dùng lại .venv-videberta không đổi gói. Tokenizer nhanh đọc tokenizer.json trực tiếp. Không cần cài gói sentencepiece riêng.

## Mã hóa đủ 80.000 dòng mỗi điều kiện

{x['tokenizer']} với {x['special']}. Trần tokenizer 512 token, bảng vị trí {config['max_position_embeddings']} mục gồm offset padding. Dùng trần chung 256. Giữ nguyên văn bản, không thêm phân đoạn từ. V2 giữ repr của số thực, các mã hex và thứ tự 26 trường. CLS ở đầu, SEP sau từng trường. Mọi ID đều so với tokenizers.Tokenizer từ tệp gốc.

| Seed | Điều kiện | Tổng token | Mean | P95 | P99 | Max | Chuỗi phân biệt |
|---|---|---:|---:|---:|---:|---:|---:|
{s}

Tổng tính cả marker trước padding. UNK, vượt trần và cắt chuỗi đều bằng 0. Không phát hiện giảm số giá trị phân biệt theo trường từ nguồn qua văn bản tới ID. [Thống kê 156 trường theo seed và điều kiện](runs/xlmr_prepare_42/fields.csv) và [độ dài](runs/xlmr_prepare_42/lengths.csv). Kiểm tra này không khẳng định bảo toàn mọi khác biệt ngữ nghĩa ngoài benchmark. Trường serialization trong run.json bước prepare kế thừa mô tả PhoBERT từ matched_data. Mô tả XLM-R chính xác nằm trong locked.json và [mã thực thi](xlmr_data.py).

## Smoke seed 42

16 dòng đầu mỗi điều kiện, eval, inference_mode, FP32 CUDA. Cùng forward lấy First và Mean. Kiểm tra mask, 26 SEP, padding phải, tính hữu hạn, Mean theo từng dòng và alignment với ID gốc. Kết quả lặp lại cùng batch trùng tuyệt đối. So riêng dòng ngắn nhất bỏ đệm với kết quả trong batch theo atol và rtol 1e−4.

| Điều kiện | Shape | Giây | Cấp phát MiB | Dự trữ MiB | Sai số padding tối đa |
|---|---|---:|---:|---:|---:|
{t}

Đỉnh working set smoke {m['peak_ram_mib']:.1f} MiB. Thời gian từng batch có thể gồm khởi động CUDA. Chọn batch 16 theo giao thức. SHA-256 backbone trước và sau là `{m['backbone']}`. [Kết quả smoke](runs/xlmr_smoke_42/run.json).
"""
with open('XLMR_TECHNICAL_VALIDATION.md','x',encoding='utf8') as f:f.write(report)

