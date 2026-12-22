# B3.4 · Kiểm chứng kỹ thuật

12/12 trường hợp đạt smoke CUDA trên train seed 42 cho cả Raw và Full. 256 dòng từng schema, mỗi pooling dùng 192 dòng thử fit và 64 dòng kiểm tra xác suất, không tính điểm chính thức. Lớp và thứ tự khớp, hai đầu ra 256 × 768 hữu hạn. Kiểm tra biến đổi nguồn nhãn, mask, lặp batch và hash tham số. [Giao thức](EXTENDED_ATTRIBUTE_B3_4_PROTOCOL.md).

| Họ | Đích | K | Sai lệch pooled tối đa | L2 tương đối tối đa | Lặp | FP64 | VRAM MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| phobert | married | 4 | 0,000002 | 0,000001 | 0,000000 | — | 571,440430 |
| phobert | occupation | 10 | 0,000002 | 0,000002 | 0,000000 | — | 571,440430 |
| phobert | balance | 2 | 0,000002 | 0,000002 | 0,000000 | — | 571,440430 |
| videberta | married | 4 | 0,000023 | 0,000017 | 0,000000 | — | 880,067871 |
| videberta | occupation | 10 | 0,000017 | 0,000011 | 0,000000 | — | 880,067871 |
| videberta | balance | 2 | 0,000022 | 0,000009 | 0,000000 | — | 880,067871 |
| xlmr | married | 4 | 0,000002 | 0,000000 | 0,000000 | — | 1115,329102 |
| xlmr | occupation | 10 | 0,000002 | 0,000000 | 0,000000 | — | 1115,329102 |
| xlmr | balance | 2 | 0,000003 | 0,000000 | 0,000000 | — | 1115,329102 |
| mdeberta | married | 4 | 0,000030 | 0,000010 | 0,000000 | 4.640732242933154e-13 | 1236,717285 |
| mdeberta | occupation | 10 | 0,000037 | 0,000009 | 0,000000 | 3.0819791163594346e-13 | 1236,717285 |
| mdeberta | balance | 2 | 0,000040 | 0,000010 | 0,000000 | 4.0678571622265736e-13 | 1236,717285 |

Bảng ghi sai lệch lớn nhất qua Raw và Full. mDeBERTa giữ phép kiểm tra FP64 CPU, mask bất biến và L2 tương đối theo V2. Không dùng tiêu chí sai lệch tuyệt đối của toàn hidden FP32 khi thay hình dạng batch cho mDeBERTa. PhoBERT giữ Underthesea. ViDeBERTa phát cảnh báo regex như B3. Không đổi regex, kiểm tra ID với tokenizer.json. XLM-R dùng metadata gốc đã xác minh. So khớp ID không bảo đảm phù hợp ngôn ngữ.

Windows 11, RTX 3050 Laptop 4 GiB, Python 3.12.0, torch 2.8.0+cu126, transformers 4.57.3, sklearn 1.8.0. Bốn môi trường qua pip check. Không cài lại thư viện. RAM khả dụng ban đầu khoảng 4,5 GiB nên dùng khối và tách tiến trình. [18 phép đối chiếu nguồn](runs/extended_attribute_b3_4/feature_checks.csv) xác minh hai lát train + validation, train + test khớp B3.3 và thay đích không đổi ma trận. Không dùng test trong smoke. Raw chung seed trong cùng schema và họ, Full riêng. [Nhật ký smoke](runs/extended_attribute_b3_4/smoke.log).
