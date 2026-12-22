# B3.1 · Tính khả thi của ba thuộc tính bổ sung

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

**Quyết định đề xuất** · Cho phép xem xét pilot nghề nghiệp và nhóm số dư tương đối. Cần chốt ý nghĩa nhãn hôn nhân trước pilot. Các quyết định dưới đây chỉ đánh giá mức sẵn sàng. B3.1 không huấn luyện, chấm test, tạo embedding hoặc triển khai giai đoạn kế tiếp.

| Mục tiêu | Kết luận | Bằng chứng và điều kiện |
|---|---|---|
| Mã hôn nhân | **CONDITIONAL GO** | 4 mã, tỷ số lớp lớn/nhỏ tối đa 13,42. Cần bảng giải mã chính thức hoặc duyệt rõ việc chỉ suy luận bốn mã ẩn danh. Chưa có căn cứ nhị phân hóa. |
| Nghề nghiệp | **GO** | Giữ nguyên 10 lớp, lớp nhỏ nhất 4.637/48.000, tỷ số tối đa 1,066. Pilot đa lớp cần kiểm thử ánh xạ và xác suất đủ 10 cột. |
| Nhóm số dư | **GO** | Phân đôi theo trung vị train cho đích tương đối. Ẩn số dư và tỷ số, kiểm tra riêng tín hiệu mạnh của monthly_ir. Chưa có căn cứ cho ngưỡng tiền tệ nghiệp vụ. |

## 1. Cơ sở khoa học và kiểm kê bằng chứng

Đọc trực tiếp [bài báo](../../../FINAL_NCKH_FJCAI2027.docx), mục III–VI cùng hướng dẫn dự án, [hồ sơ phục hồi](RECOVERY.md), [kiểm toán B1](MULTI_ATTRIBUTE_B1_AUDIT.md), [proxy](MULTI_ATTRIBUTE_PROXY_AUDIT.md), [B1.1](MULTI_ATTRIBUTE_B1_1_PROTOCOL.md), giao thức và báo cáo [B2](MULTI_ATTRIBUTE_B2_OFFICIAL_REPORT.md), [B3](MULTI_ATTRIBUTE_B3_OFFICIAL_REPORT.md) và [so sánh địa lý](runs/transformer_comparison_final/TRANSFORMER_COMPARISON_FINAL_REPORT.md). Giữ tám mô-đun. Bài báo đề xuất đối chứng suy luận TP.HCM và churn hồi cứu bằng LR/HGB. Mã trong dự án tái dựng phương pháp, có giả định sinh nhiễu hậu nghiệm, chưa chứng minh trùng toàn bộ mã và RNG gốc. Bốn Transformer là phần mở rộng của đồ án. B1–B3 mở rộng tiếp sang giới tính và tuổi. B3.1 là thăm dò hậu nghiệm sau các giai đoạn đó.

| Hồ sơ | Khóa thực nghiệm duy nhất | Cặp Raw–Full | Căn cứ |
|---|---:|---:|---|
| Địa lý | 60 | 30 | [Kiểm toán](runs/transformer_comparison_final/audit_summary.csv) và hash trong hồ sơ khóa B2 |
| B2 · hai thuộc tính, LR/HGB | 24 | 12 | [Audit B2](runs/multi_attribute_b2_official/audit.json), run.json và locked.json |
| B3 · hai thuộc tính, encoder | 96 | 48 | [Audit B3](runs/multi_attribute_b3/audit.json), khóa probe và complete.json |
| **Tổng hiện hữu** | **180** | **90** | Không cộng lượt pilot, churn hay 60 fit tái dựng lần nữa |

Đã kiểm tra khóa, đủ điều kiện theo seed, đối chiếu ΔAUC từ bảng chỉ số với bảng khoảng, kiểm tra SHA-256 liên kết qua manifest. [Biên bản](runs/extended_attribute_b3_1/audit.json) và [bảng đối chiếu](runs/extended_attribute_b3_1/existing_evidence.csv) ghi kết quả. Không tái chạy hoặc tính lại dự đoán. Nếu cả ba mục tiêu mới được duyệt và hoàn tất, quy mô tối đa là 6 thuộc tính × 10 phương pháp × 2 điều kiện × 3 seed = 360 tổ hợp, 180 cặp.

## 2. Dữ liệu và giới hạn truy cập

CSV tổng hợp 80.000 × 26, SHA-256 `a5f4fed25cef97024b257c79be72651bc16fada2df1a395b8a4a8b0ba889db40`. ID duy nhất. [Phân hoạch](runs/final_reconstruction/split_indices.csv) SHA-256 `65ad70554acf6d4cc88ffc970debf62f47c09ffc3f3b1abf10c12931835db2ab` khớp verified_run theo nội dung và thứ tự. Mỗi seed 42–44 phủ đủ chỉ số 0–79.999 đúng một lần, 48.000/16.000/16.000, kế thừa phân tầng địa lý × churn.

[Từ điển 26 cột](runs/extended_attribute_b3_1/data_dictionary.csv) dùng toàn CSV chỉ để kiểm kê kiểu, số giá trị phân biệt và số thiếu. Không dùng phân phối validation/test để thiết kế. Mọi thống kê dưới đây lấy riêng train của từng seed. Các tập train có giao nhau. Không cộng làm 144.000 quan sát độc lập.

![Lớp trên train](runs/extended_attribute_b3_1/figures/train_classes.png)

## 3. Mã hôn nhân

Cột married kiểu int64, không thiếu trong train. Bảng ghi số dòng, mẫu số 48.000 mỗi cột.

| Mã | 42 | 43 | 44 |
|---|---:|---:|---:|
| 0 | 9.930 | 9.923 | 9.914 |
| 1 | 31.965 | 31.948 | 32.001 |
| 2 | 3.676 | 3.711 | 3.701 |
| 3 | 2.429 | 2.418 | 2.384 |

Mã 1 chiếm khoảng 66,6%, mã 3 khoảng 5%. Không có tài liệu xác nhận 1 là đã kết hôn hay 0 là độc thân. Không diễn giải thứ tự số như thang đo. Thiết kế bốn lớp khả thi về kích thước, nhưng không tự gộp 0/2/3. Nếu không có từ điển, cần giới hạn tuyên bố ở khả năng suy ra mã tổng hợp. Tuổi có liên hệ trên train nhưng đã bị loại theo phạm vi B2.

## 4. Nghề nghiệp

| Chuỗi CSV | 42 | 43 | 44 |
|---|---:|---:|---:|
| Chủ Doanh nghiệp nhỏ | 4.809 | 4.745 | 4.737 |
| Giáo viên/Giảng viên | 4.799 | 4.793 | 4.833 |
| Hưu trí | 4.698 | 4.719 | 4.637 |
| Kinh doanh/Bán hàng | 4.776 | 4.859 | 4.758 |
| Kế toán/Tài chính | 4.815 | 4.705 | 4.848 |
| Kỹ sư/Chuyên viên IT | 4.977 | 4.918 | 4.889 |
| Lao động phổ thông | 4.826 | 4.719 | 4.884 |
| Nhân viên văn phòng/Công chức | 4.793 | 4.872 | 4.828 |
| Nội trợ/Sinh viên | 4.838 | 4.841 | 4.801 |
| Quản lý/Lãnh đạo | 4.669 | 4.829 | 4.785 |

Cùng 10 chuỗi trên ba train. Mỗi lớp 9,66–10,37%. Chuẩn hóa NFC và bỏ khoảng trắng biên không làm thay đổi chuỗi. So sánh không phân biệt hoa thường không gây nhập lớp. Giữ nguyên các nhóm ghép có sẵn, không suy diễn thành nghề riêng. Chưa kiểm tra nhãn ngoài train nên chưa thể cam kết không xuất hiện lớp mới. Có thể kế thừa split với quy tắc dừng khi gặp nhãn ngoài từ điển.

## 5. Số dư

Balance là biến số dư theo tên và đề bài. Bài báo xác nhận phép nhiễu và công thức, không xác nhận loại tài khoản, thời điểm hay đơn vị. Không gán VND. Không có số 0, âm hay thiếu trên ba train. Min 408.663 và max 1.000.000.000 ở cả ba. Max lặp 27/33/31 lần, chưa đủ chứng cứ có quy tắc cắt trần.

| Seed | Q1 | Trung vị | Q3 | P99 | Trên Q3 + 1,5 IQR |
|---|---:|---:|---:|---:|---:|
| 42 | 14.710.078,25 | 30.984.223 | 69.407.243,25 | 441.180.303,8 | 4.519 |
| 43 | 14.641.237,75 | 30.902.758 | 69.339.374,75 | 448.706.605,3 | 4.570 |
| 44 | 14.648.958,75 | 30.760.456,5 | 68.945.245,75 | 434.549.720,4 | 4.521 |

![Phân phối tích lũy](runs/extended_attribute_b3_1/figures/balance_train.png)

Đuôi phải dài. Khoảng 9,4–9,5% vượt hàng rào trên, không có dòng dưới hàng rào dưới. Đây là cờ mô tả, không tự loại hay winsorize. Mỗi train chia đôi chính xác 24.000/24.000 theo trung vị, không có giá trị bằng ngưỡng. Ba nhóm phân vị cũng cho 16.000 mỗi nhóm. [Thống kê](runs/extended_attribute_b3_1/balance_train.csv) và [phân phối có tỷ lệ](runs/extended_attribute_b3_1/target_distribution_train.csv).

## 6. Quyết định thiết kế

Khuyến nghị schema riêng từng đích trên nền 14 trường B2 để mô phỏng bên nhận biết hai trường ứng viên còn lại. Đặc biệt, nghề nghiệp liên hệ mạnh với nhóm số dư. Ẩn đồng thời sẽ thay đổi câu hỏi nghiên cứu. Chỉ chọn bộ chung nếu giả định công bố thực tế là giữ kín cả ba. Ước tính toàn bộ phương án riêng khoảng 5,9–11,6 giờ và dự trù 33–48 GiB trống. Xem [kiểm toán](EXTENDED_ATTRIBUTE_LEAKAGE_AUDIT.md), [đề xuất](EXTENDED_ATTRIBUTE_PROTOCOL_PROPOSAL.md) và [tài nguyên](EXTENDED_ATTRIBUTE_RESOURCE_ESTIMATE.md). Chờ phê duyệt trước pilot.
