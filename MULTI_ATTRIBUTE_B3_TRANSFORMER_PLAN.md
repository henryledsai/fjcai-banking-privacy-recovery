# B3 · Kế hoạch đánh giá encoder đóng băng

**Chỉ lập kế hoạch.** B2 đã đánh giá LR/HGB. Chưa triển khai B3, chưa trích xuất vector mới. Cần phê duyệt giao thức trước khi chạy. Mục tiêu là đo khả năng suy luận từ đúng bản phát hành 14 trường của B2. Giữ cả hai nhãn dù đã biết kết quả LR/HGB. Mọi so sánh thăm dò phải công khai việc đã xem test B2.

## Khả năng tái sử dụng

| Thành phần có sẵn | Có thể kế thừa | Thay đổi cần thiết nếu được duyệt |
|---|---|---|
| [B2](multi_b2.py) | Hai nhãn, phân hoạch và hàm features | Kiểm tra hash 6 ma trận, không gọi lại chu trình fit hoặc score B2 |
| [PhoBERT](phobert_serialization.py) và [runner](frozen_probe.py) | Chuẩn hóa field_text, tách từ Underthesea, trích xuất theo khối | Thay kiểm tra 26 SEP bằng đúng 14, kiểm tra schema mới, tách đường dẫn và cache |
| [ViDeBERTa](vi_inputs.py) và [fit](vi_series_fit.py) | PyVi, tokenizer riêng, kiểm tra vector và pooling | Tách bộ nạp dữ liệu khỏi nguồn nhãn địa lý. Đọc thứ tự B2, kiểm tra 14 trường |
| [XLM-R](xlmr_data.py) | Văn bản không tách từ và tokenizer riêng | Thay ràng buộc 26 trường. Đổi khóa chạy và kiểm tra căn chỉnh |
| [mDeBERTa-v3](mdeberta_data.py) và [fit V2](mdeberta_fit_v2.py) | SentencePiece, pooling theo mask và quy tắc hội tụ V2 | Thay cả kiểm tra 26 SEP ở chuẩn bị và forward. Giữ môi trường riêng |

Không chạy trực tiếp các runner địa lý. Đề xuất adapter mới đọc schema đã khóa, xác minh không có tên, token tên, tuổi, giới tính, nhãn cũ, ID hoặc index trong chuỗi. Lưu row_index ở tệp ghép riêng. Giữ cách biểu diễn V2 với CLS đầu và SEP sau từng giá trị, không thêm tên cột. Kiểm tra độ dài, UNK, trùng chuỗi và thứ tự. Đệm phải động, trần 256, dừng nếu vượt trần. Không cắt hoặc bỏ mẫu. Ghim checkpoint, tokenizer, thư viện và mã trước khi fit.

## 96 probe và chia sẻ biểu diễn

4 encoder × 2 cách gộp × 2 nhãn × 2 điều kiện × 3 seed = **96 probe**, tức 48 cặp Raw/Full. Không tính 24 tổ hợp B2 vào 96. Đóng băng FP32, eval và inference_mode. Một lượt forward cung cấp First Token và Masked Mean Pooling trên token nội dung, bỏ marker và padding.

- Tạo mới toàn bộ embedding. Cấm vector địa lý vì chứa cả hai nhãn và cấm đầu vào 15 trường B1 có tên. Hai nhiệm vụ dùng chung cache B3 sau khi xác nhận nội dung, hash mô hình, tokenizer, điều kiện, pooling và chỉ số khớp.
- Mỗi encoder cần 1 Raw theo đúng thứ tự CSV nếu kiểm tra trùng giữa seed đạt, cùng 3 Full riêng do token và nhiễu. Tổng 16 lượt biểu diễn 80.000 dòng, tương đương 1.280.000 bản ghi qua encoder, 32 ma trận sau pooling. Chia sẻ giữa nhãn giảm một nửa forward so với việc lặp hai lần. Không chia sẻ mô hình phân loại, ngưỡng hoặc xác suất.
- Kiểm tra checksum, số chiều, giá trị hữu hạn, độ phân tán, rank hiệu dụng và tái trích xuất 16 dòng đầu mỗi khối, sai số tuyệt đối tối đa dưới 10⁻⁵. Fit StandardScaler và LR trên train cho từng probe. Đề xuất C=1, L2, LBFGS, tol=1e−4, tối đa 1.000 vòng, riêng mDeBERTa-v3 theo V2 là 5.000. Dừng khi không hội tụ.
- Khóa toàn bộ 96 mô hình và ngưỡng theo validation trước bất kỳ chấm test B3 nào. Báo đủ hai pooling. Giữ định nghĩa chỉ số, 200 bootstrap ghép cặp theo lớp và giới hạn diễn giải của B2. Không dùng test B2 để chọn checkpoint hoặc bỏ nhãn yếu.

## Dự toán trên RTX 3050 Laptop 4 GiB

Theo [nhật ký địa lý](runs/transformer_comparison_final/computational_cost.csv), cộng thời gian forward và pooling với Raw dùng lại, lấy cực đại riêng của từng cột VRAM. Chưa có số đo trực tiếp cho 14 trường.

| Encoder | Forward cũ (phút) | VRAM cấp phát / dự trữ tối đa (MiB) |
|---|---:|---:|
| PhoBERT | 47,2 | 626 / 792 |
| ViDeBERTa | 62,9 | 1.020 / 1.268 |
| XLM-R | 46,7 | 1.164 / 1.366 |
| mDeBERTa-v3 | 63,4 | 1.368 / 1.682 |

Tổng forward cũ khoảng 3,67 giờ, gấp đôi chi phí fit 48 probe cũ khoảng 18,7 phút cho hai nhãn. Dự trù **5–8 giờ** kể cả mã hóa, I/O, bootstrap và kiểm toán, chạy tuần tự từng encoder, dành 3–4 GiB VRAM kể cả CUDA. Không giả định thời gian giảm tuyến tính theo số trường.

Một ma trận FP32 80.000 × 768 cần 234,375 MiB. Với 32 ma trận, dung lượng là 7,32 GiB. Nếu Raw không chia sẻ giữa seed, 48 ma trận cần 10,99 GiB. Dự trù 20–30 GiB đĩa trống cho cache, tệp tạm, xác suất và báo cáo khi trọng số đã có. Xác minh lại tài nguyên khi được phép triển khai.
