# XLM-R Base • Kiểm chứng kỹ thuật trước thực nghiệm

**Đạt.** Đã khóa [giao thức](XLMR_FROZEN_PROBE_PROTOCOL.md) lúc 2026-12-19T21:14:50.659591+07:00. [Manifest](runs/xlmr_prepare_42/locked.json) ghi SHA-256 mã nguồn, ID theo seed và giao thức. Không chấm test trong bước này.

## Nguồn và môi trường

[FacebookAI/xlm-roberta-base](https://huggingface.co/FacebookAI/xlm-roberta-base/tree/e73636d4f797dec63c3081bb6ed5c7b0bb3f2089) tại `e73636d4f797dec63c3081bb6ed5c7b0bb3f2089`. [Model card](runs/xlmr_prepare_42/model/README.md) do Hugging Face viết ghi MIT và tiền huấn luyện trên 100 ngôn ngữ. Dùng encoder đa ngôn ngữ để kiểm tra biểu diễn văn bản tiếng Việt xen số, ngày và mã ngẫu nhiên. [Metadata](runs/xlmr_prepare_42/source.json) và Git blob hoặc SHA-256 LFS được đối chiếu khi tải. SHA-256 model.safetensors là `6fd4797bc397c3b8b55d6bb5740366b57e6a3ce91c04c77f22aafc0c128e6feb`.

Cấu hình XLMRobertaForMaskedLM có 278,885,778 phần tử tham số lưu trong safetensors tính một lần cho trọng số dùng chung. AutoModel nạp XLMRobertaModel với 277,453,056 tham số thực, 12 tầng, 12 head attention, chiều ẩn 768, FFN 3072, từ vựng 250,002. Bỏ MLM head, không tạo pooler hay classifier. Mỗi tham số backbone đã so bằng từng phần tử với safetensors. Chỉ nạp cục bộ, trust_remote_code=False.

Windows 11, Python 3.12, Transformers 4.57.3, PyTorch 2.8.0+cu126, CUDA 12.6, NVIDIA GeForce RTX 3050 Laptop GPU. Khi khảo sát còn khoảng 71,24 GiB ổ D, 3,39 GiB RAM và 3.618 MiB VRAM. Dùng lại .venv-videberta không đổi gói. Tokenizer nhanh đọc tokenizer.json trực tiếp. Không cần cài gói sentencepiece riêng.

## Mã hóa đủ 80.000 dòng mỗi điều kiện

XLMRobertaTokenizerFast với {'<s>': 0, '</s>': 2, '<unk>': 3, '<pad>': 1, '<mask>': 250001}. Trần tokenizer 512 token, bảng vị trí 514 mục gồm offset padding. Dùng trần chung 256. Giữ nguyên văn bản, không thêm phân đoạn từ. V2 giữ repr của số thực, các mã hex và thứ tự 26 trường. CLS ở đầu, SEP sau từng trường. Mọi ID đều so với tokenizers.Tokenizer từ tệp gốc.

| Seed | Điều kiện | Tổng token | Mean | P95 | P99 | Max | Chuỗi phân biệt |
|---|---|---:|---:|---:|---:|---:|---:|
| 42 | raw | 7559525 | 94.49 | 100.0 | 103.0 | 109 | 80000 |
| 42 | full | 11954762 | 149.43 | 156.0 | 159.0 | 168 | 80000 |
| 43 | raw | 7559525 | 94.49 | 100.0 | 103.0 | 109 | 80000 |
| 43 | full | 11946463 | 149.33 | 156.0 | 159.0 | 165 | 80000 |
| 44 | raw | 7559525 | 94.49 | 100.0 | 103.0 | 109 | 80000 |
| 44 | full | 11947130 | 149.34 | 157.0 | 160.0 | 168 | 80000 |

Tổng tính cả marker trước padding. UNK, vượt trần và cắt chuỗi đều bằng 0. Không phát hiện giảm số giá trị phân biệt theo trường từ nguồn qua văn bản tới ID. [Thống kê 156 trường theo seed và điều kiện](runs/xlmr_prepare_42/fields.csv) và [độ dài](runs/xlmr_prepare_42/lengths.csv). Kiểm tra này không khẳng định bảo toàn mọi khác biệt ngữ nghĩa ngoài benchmark. Trường serialization trong run.json bước prepare kế thừa mô tả PhoBERT từ matched_data. Mô tả XLM-R chính xác nằm trong locked.json và [mã thực thi](xlmr_data.py).

## Smoke seed 42

16 dòng đầu mỗi điều kiện, eval, inference_mode, FP32 CUDA. Cùng forward lấy First và Mean. Kiểm tra mask, 26 SEP, padding phải, tính hữu hạn, Mean theo từng dòng và alignment với ID gốc. Kết quả lặp lại cùng batch trùng tuyệt đối. So riêng dòng ngắn nhất bỏ đệm với kết quả trong batch theo atol và rtol 1e−4.

| Điều kiện | Shape | Giây | Cấp phát MiB | Dự trữ MiB | Sai số padding tối đa |
|---|---|---:|---:|---:|---:|
| raw | 16 × 100 × 768 | 0.3854 | 1123.5 | 1198.0 | 5.7e-06 |
| full | 16 × 153 × 768 | 0.1398 | 1155.0 | 1260.0 | 1.2e-05 |

Đỉnh working set smoke 4410.7 MiB. Thời gian từng batch có thể gồm khởi động CUDA. Chọn batch 16 theo giao thức. SHA-256 backbone trước và sau là `1c21a6c5cdf00bdbb62dda5860409185ae23cfad7552a0d88677a20926fa7758`. [Kết quả smoke](runs/xlmr_smoke_42/run.json).
