# Đề xuất B2 · Đánh giá suy luận nhiều thuộc tính

**Chưa phê duyệt triển khai B2.** Đọc [kiểm toán B1](MULTI_ATTRIBUTE_B1_AUDIT.md) trước khi khóa thiết kế. Giữ tám mô-đun và toàn bộ kết quả địa lý. Mở rộng chỉ gồm hai tác vụ nhị phân độc lập trên cùng bản phát hành. Churn vẫn là thước đo hữu dụng riêng.

## Quyết định cần chốt sau B1

Tên hoặc token tên cho phép tra giới tính gần như toàn bộ validation. Đề xuất giữ đúng 15 trường để nghiên cứu rủi ro của bản phát hành này, với điều kiện công khai khả năng tra cứu và báo cáo độ phủ cùng tỷ lệ khớp trên các tên đã thấy. Không kết luận giới tính được bảo vệ từ AUC thấp của LR/HGB. Không dùng phép tra cứu để tạo đầu vào cho mô hình.

Nếu mục tiêu là đo tín hiệu còn lại khi ẩn cả tên, cần phê duyệt giao thức khác, kiểm toán lại biểu diễn và lập pilot riêng. Không âm thầm bỏ tên, đổi seed, chia lại theo tên hoặc thêm một điều kiện vào 120 tổ hợp. Trước khi mở B2, quyết định cách xử lý proxy, ghi nhận nguồn sinh chưa xác minh, kiểm tra đối chiếu cục bộ và khóa giao thức có phiên bản.

## Thiết kế đề xuất

- **Nhãn** dùng female = 1, male = 0 và tuổi ≥ 50 = 1. Giữ mốc đã chọn sau khi xem thống kê tổng thể. Không chọn lại theo validation hoặc test. Hai bài toán tách biệt, không đưa nhãn này vào mô hình kia.
- **Đối thủ** biết chính sách, có dữ liệu phụ cùng phân phối và nhãn train, validation cho từng mục tiêu. Chỉ nhận đặc trưng phát hành ở test. Không nhận bảng ánh xạ, khóa, chỉ số dòng hay nhãn test. Việc ghép theo token lặp vẫn khả thi.
- **Dữ liệu** ghim SHA-256 và [phân hoạch](runs/final_reconstruction/split_indices.csv) như B1. Không phân tầng lại. Tách đồng thời gender, age trước release_features, loại origin_province, exit, khóa và digest. Chọn đúng FIELDS theo [pilot](optionB/pilot_b.py), kiểm tra thứ tự, kiểu và tính bất biến khi thay riêng nhãn. Raw giữ tên và địa chỉ. Full dùng token và nhiễu gốc σ = 0,01. Lưu riêng mã dòng để ghép, không tuần tự hóa chúng.
- **Cấu hình** khóa mã, thư viện, checkpoint, tokenizer, batch, RNG, dấu vân tay dữ liệu và kế hoạch phân tích trước chạy. Dùng LR/HGB theo [evaluation.py](evaluation.py), fit tiền xử lý trên train. Lập thư mục mới, dừng khi sai schema, thứ tự, lỗi hội tụ, thiếu mẫu, trùng khóa hoặc có bằng chứng nhãn mới đi vào biểu diễn.
- **Encoder** dùng checkpoint đã kiểm toán của PhoBERT, ViDeBERTa, XLM-R, mDeBERTa-v3. Chuyển quy tắc [tuần tự hóa V2](TRANSFORMER_COMPARISON_PROTOCOL.md) sang 15 giá trị, không thêm tên cột, CLS đầu, SEP sau mỗi trường, đệm phải, trần 256. Kiểm tra độ dài, UNK và va chạm. Dừng nếu vượt, không cắt. Đóng băng FP32, eval và inference_mode. First và Mean lấy từ một lần forward, Mean bỏ marker và padding. StandardScaler và LR riêng từng probe, train-only, L2, C = 1, LBFGS, tol = 1e−4, tối đa 1.000 vòng, riêng mDeBERTa-v3 theo [V2](MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md) là 5.000.
- **Khóa trước test** tối đa balanced accuracy trên validation, thêm 0,5, hòa theo np.isclose thì ưu tiên gần 0,5 rồi nhỏ hơn. Khóa tất cả cấu hình, mô hình và ngưỡng trước khi chấm test một lần sau phê duyệt. Không dùng test chọn đặc trưng, pooling hay mục tiêu.

| Nhóm | Phép đếm | Kết quả mới |
|---|---|---:|
| LR/HGB | 2 nhãn × 2 mô hình × 3 seed × 2 điều kiện | 24 |
| Frozen Encoder + Linear Probing | 2 nhãn × 4 encoder × 2 pooling × 3 seed × 2 điều kiện | 96 |
| Tổng | 60 cặp Raw/Full trên cùng dòng | 120 |

## Đánh giá và kiểm toán

Chính là ROC-AUC và ΔAUC Full − Raw theo nhãn, phương pháp, seed. Báo AP, PR-AUC, BA, precision, recall, F1, ma trận nhầm lẫn, Brier, log loss, tỷ lệ dương và đối chứng xác suất hằng từ train. Với giới tính, trình bày riêng chẩn đoán trùng tên của B1 để người đọc thấy giới hạn của họ mô hình. Không gộp chẩn đoán này vào 120 kết quả.

Dùng 200 bootstrap ghép cặp phân tầng theo nhãn đang xét trên cùng dòng mỗi cặp, phân vị 2,5% và 97,5%. Ghi seed RNG. Báo từng seed và trung bình ± SD mẫu. Không gộp mẫu trùng giữa các seed, không lấy trung bình cận CI. Khoảng có điều kiện trên mô hình đã fit, mang tính mô tả khi có nhiều so sánh. Đối chiếu lại từ xác suất lưu, nhãn, thứ tự, ngưỡng và checksum. Báo cáo tổng hợp không chứa tên hay token cá nhân.

Phạm vi khám phá vì đã xem thống kê tổng thể và validation, phân hoạch dùng lại. Không diễn giải khác biệt với địa lý như hiệu ứng thuần của nhãn vì số trường khác nhau. Không ghép trực tiếp churn của biểu diễn cũ thành đánh đổi cho 15 trường. Cần đánh giá hữu dụng trên đúng biểu diễn nếu muốn kết luận đó.

## Tài nguyên dự kiến nếu B2 được duyệt

Ước lượng theo [chi phí địa lý đã lưu](runs/transformer_comparison_final/computational_cost.csv) trên RTX 3050 Laptop 4 GiB, chạy tuần tự. Đây là mốc lập kế hoạch, chưa đo Transformer B1.

| Encoder | Forward và pooling cũ, phút | VRAM cấp phát / dự trữ tối đa, MiB |
|---|---:|---:|
| PhoBERT | 47,2 | 626 / 792 |
| ViDeBERTa | 62,9 | 1.020 / 1.268 |
| XLM-R | 46,7 | 1.164 / 1.366 |
| mDeBERTa-v3 | 63,4 | 1.368 / 1.682 |

- **Thời gian** tổng forward cũ khoảng 3,67 giờ. Hai lần chi phí fit probe cũ khoảng 18,7 phút. Dự trù 5–8 giờ cho toàn bộ B2 với cache dùng chung, gồm tiền xử lý, LR/HGB, ghi đĩa, bootstrap và kiểm tra. Đây là dự toán, phụ thuộc độ dài chuỗi, hội tụ, tốc độ I/O và tải máy. Nếu phải trích xuất lại riêng cho từng nhãn, riêng forward có thể tăng thêm khoảng 3,67 giờ.
- **VRAM** dự trù 3–4 GiB khả dụng cho một encoder tại một thời điểm, gồm khoảng trống cho CUDA. LR/HGB và probe tuyến tính chạy CPU. Kiểm tra đỉnh thực tế khi B2 được duyệt.
- **Đĩa** mỗi ma trận 80.000 × 768 × 4 byte ≈ 234,4 MiB. Với 4 encoder × 2 pooling × (1 Raw + 3 Full), cần 32 ma trận, khoảng 7,32 GiB. Nếu không chia sẻ Raw giữa seed, 48 ma trận cần 10,99 GiB. Dự trù 20–30 GiB trống cho cache, xác suất, tệp tạm và báo cáo nếu trọng số đã có. Ổ D còn khoảng 63,3 GiB lúc kiểm tra.
- **Tái sử dụng** cấm dùng embedding địa lý. Tạo mới từ 15 trường. Chỉ chia sẻ giữa hai nhãn khi khớp hoàn toàn schema, giá trị, tokenizer, checkpoint, pooling, điều kiện, seed liên quan, checksum và thứ tự row_index. Raw có thể lưu một lần theo thứ tự CSV rồi chọn theo phân hoạch sau xác minh. Full phải tách theo seed. Không chia sẻ nhãn, bộ phân loại, ngưỡng hoặc dự đoán. Kiểm tra vector hữu hạn, phương sai, tái trích xuất mẫu và sai số theo giao thức trước khi dùng cache.
