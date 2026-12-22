# mDeBERTa-v3 Base • Kiểm chứng kỹ thuật trước thực nghiệm

**Đạt.** Đã khóa [giao thức](MDEBERTA_FROZEN_PROBE_PROTOCOL.md) lúc 2026-12-19T22:27:32.887896+07:00. [Manifest](runs/mdeberta_prepare_42/locked.json) ghi SHA-256 mã nguồn, ID theo seed và giao thức. Không chấm test trong bước này.

## Nguồn và môi trường

[microsoft/mdeberta-v3-base](https://huggingface.co/microsoft/mdeberta-v3-base/tree/a0484667b22365f84929a935b5e50a51f71f159d) tại `a0484667b22365f84929a935b5e50a51f71f159d`. [Model card](runs/mdeberta_prepare_42/model/README.md) và metadata ghi MIT. Đây là mDeBERTa-v3 đa ngôn ngữ của Microsoft tiền huấn luyện trên CC100. Khác với DeBERTa-v3 tiếng Anh và ViDeBERTa của Fsoft-AIC, bản này sử dụng bộ từ vựng SentencePiece đa ngôn ngữ riêng. [Metadata](runs/mdeberta_prepare_42/source.json) và Git blob hoặc SHA-256 LFS được đối chiếu khi tải. SHA-256 pytorch_model.bin là `6f89419baf0f1aaad5cab7d53901e36a8c1af8f6b4ab58b15db9af32df656ead`. Không nạp tệp generator riêng.

AutoModel dùng DebertaV2Model theo cấu hình deberta-v2 của Transformers với attention tương đối p2c và c2p. Tên lớp V2 phản ánh cách triển khai kiến trúc của Transformers. Kiểm tra trực tiếp cho 278,218,752 tham số backbone, gồm 192,769,536 trong embeddings và 85,449,216 trong encoder. Tệp gốc lưu 473,209,209 phần tử tensor kể cả các thành phần không dùng. Có 12 tầng, 12 đầu attention, chiều ẩn 768, FFN 3072. Đối chiếu từng tham số backbone với checkpoint gốc. Không tạo pooler hay classifier. Nạp cục bộ, weights_only=True và trust_remote_code=False.

Windows 11, Python 3.12, Transformers 4.57.3, PyTorch 2.8.0+cu126, CUDA 12.6, NVIDIA GeForce RTX 3050 Laptop GPU. Trước chạy còn khoảng 67,37 GiB ổ D, 3,88 GiB RAM, 3.457 MiB VRAM. .venv-mdeberta có SentencePiece 0.2.3 riêng, đọc lại các gói từ .venv-videberta và .venv-phobert mà không thay đổi hai môi trường này.

## Mã hóa đủ 80.000 dòng mỗi điều kiện

DebertaV2Tokenizer với {'[CLS]': 1, '[SEP]': 2, '[UNK]': 3, '[PAD]': 0, '[MASK]': 250101}. SentencePiece có 250,101 mục và 250,102 kể cả token thêm, ma trận embedding có 251,000 hàng. Trần kiến trúc 512 token, trần thí nghiệm 256. AutoTokenizer use_fast=False đối chiếu toàn bộ ID từng giá trị với spm.model gốc. V2 giữ repr cho số thực, giữ văn bản nguyên bản và mã hex, không phân đoạn từ. CLS đầu chuỗi và SEP sau mỗi trường.

| Seed | Điều kiện | Tổng token | Mean | P95 | P99 | Max | Chuỗi phân biệt |
|---|---|---:|---:|---:|---:|---:|---:|
| 42 | raw | 7633920 | 95.42 | 101.0 | 104.0 | 110 | 80000 |
| 42 | full | 10834429 | 135.43 | 143.0 | 146.0 | 155 | 80000 |
| 43 | raw | 7633920 | 95.42 | 101.0 | 104.0 | 110 | 80000 |
| 43 | full | 10777725 | 134.72 | 142.0 | 144.0 | 150 | 80000 |
| 44 | raw | 7633920 | 95.42 | 101.0 | 104.0 | 110 | 80000 |
| 44 | full | 10826658 | 135.33 | 143.0 | 147.0 | 155 | 80000 |

Tổng tính cả marker trước padding. UNK, vượt trần và cắt chuỗi đều bằng 0. Không phát hiện giảm số giá trị phân biệt theo trường từ nguồn qua văn bản tới ID. [Thống kê 156 trường theo seed và điều kiện](runs/mdeberta_prepare_42/fields.csv) và [độ dài](runs/mdeberta_prepare_42/lengths.csv). Kiểm tra này không khẳng định bảo toàn mọi khác biệt ngữ nghĩa ngoài benchmark. Mô tả trong run.json và locked.json đã đối chiếu với [adapter](mdeberta_data.py) và smoke. Cấu hình thực thi là `V2 field_text, original text, no word segmentation, DebertaV2Tokenizer (SentencePiece spm.model), CLS + 26 x (content SEP), right padding, no truncation`.

## Smoke seed 42

16 dòng đầu mỗi điều kiện, eval, inference_mode, FP32 CUDA. Cùng forward lấy First và Mean. Kiểm tra mask, 26 SEP, padding phải, tính hữu hạn, Mean theo từng dòng và alignment với ID gốc. Kết quả lặp lại cùng batch trùng tuyệt đối. [Smoke ban đầu](runs/mdeberta_smoke_42/smoke.err) không đạt allclose từng phần tử toàn bộ hidden state khi so dòng ngắn nhất bỏ đệm với batch ở atol và rtol 1e−4. Trước fit, tách kiểm tra ngữ nghĩa mask và sai số số học. Thay toàn bộ ID bị che ở cùng kích thước không làm thay đổi bất kỳ vị trí nội dung nào. Đối chứng CPU FP64 cho sai lệch tối đa 3.76e-13. Trong FP32, sai lệch L2 tương đối toàn bộ hidden state tối đa 7.11e-06. Hai vector đầu vào LR đều đạt allclose ban đầu, sai lệch tuyệt đối tối đa 1.9e-05. Chênh lệch phù hợp với làm tròn khi thay đổi kích thước phép toán. Dùng cùng FP32 và batch 16 cho thí nghiệm. Kiểm tra alignment cùng batch vẫn yêu cầu <1e−5. Bảng sau báo sai lệch lớn nhất toàn hidden state khi thay đổi kích thước batch.

| Điều kiện | Shape | Giây | Cấp phát MiB | Dự trữ MiB | Sai số padding tối đa |
|---|---|---:|---:|---:|---:|
| raw | 16 × 100 × 768 | 0.5412 | 1271.3 | 1364.0 | 0.00019 |
| full | 16 × 141 × 768 | 0.2780 | 1348.2 | 1478.0 | 0.00021 |

Đỉnh working set smoke 8117.6 MiB. Thời gian từng batch có thể gồm khởi động CUDA. Chọn batch 16 theo giao thức. SHA-256 backbone trước và sau là `26b69ca4967c285f7fa3b7705c7a08d024f2d3843f923d5d5f7fb6a233a03a25`. [Kết quả smoke](runs/mdeberta_smoke_42/run.json).
