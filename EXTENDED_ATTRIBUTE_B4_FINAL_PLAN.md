# Kế hoạch B4 · Tổng hợp bằng chứng sáu thuộc tính

**Chờ phê duyệt.** B3.4.1 dừng ở kiểm toán và hợp nhất. B4 dự kiến tổng hợp bằng chứng đã lưu, không huấn luyện hoặc chấm lại test.

## Nguồn và đơn vị đếm

| Phần | Số tổ hợp chính | Cặp chính | Nguồn |
|---|---:|---:|---|
| Địa lý | 60 | 30 | [Bảng đã kiểm toán](runs/transformer_comparison_final/comparison_60.csv) |
| Giới tính và nhóm tuổi, LR/HGB | 24 | 12 | [B2](runs/multi_attribute_b2_official/metrics_24.csv) |
| Giới tính và nhóm tuổi, encoder | 96 | 48 | [B3](runs/multi_attribute_b3/metrics_96.csv) |
| Ba đích mở rộng, LR/HGB | 36 | 18 | [B3.3](runs/extended_attribute_b3_3_official/metrics_36.csv) |
| Ba đích mở rộng, encoder | 144 | 72 | [B3.4 hợp nhất](runs/extended_attribute_b3_4_complete/metrics_144.csv) |

Mỗi đích có 10 phương pháp × 2 điều kiện × 3 seed. Chỉ lấy một bản ghi theo khóa đích, họ, pooling, điều kiện, seed. Với LR/HGB ghi rõ pooling không áp dụng. Không cộng lại 134 dòng ban đầu, 10 dòng V2, các lần thử lỗi, pilot hoặc churn. Giữ [12 lượt monthly_ir](MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md) riêng. Khoảng OvR phụ không tăng mẫu số cặp chính.

## Công việc và tiêu chí nghiệm thu dự kiến

1. Đối chiếu hash, nguồn gốc và ánh xạ nhãn, schema, split, ngưỡng và phiên bản giao thức. Kiểm tra 360 khóa duy nhất và 180 cặp cùng dòng. Nếu không khớp thì dừng phần liên quan.
2. Lập bảng theo từng thuộc tính, báo Raw, Full, Δ và SD mẫu qua ba seed, CI từng cặp và baseline. Tách Macro F1, AUC OvR và ROC-AUC nhị phân. Ghi rõ các giả định công bố khác nhau theo đích.
3. Giải thích mức tập trung dự đoán, recall thiểu số, proxy và tín hiệu còn lại. Phân biệt biến động giữa pooling và hiệu Full − Raw. Không chọn cấu hình theo test.
4. Lập phụ lục phương pháp cho 200 và 2.000 lần bootstrap ở các giai đoạn khác nhau, ngoại lệ mDeBERTa V2 và 10 lượt phục hồi đã duyệt. Không gộp seed như tập độc lập, không trung bình cận, không suy ra p-value từ CI. Giữ kết luận khám phá do đa so sánh và tái sử dụng benchmark tổng hợp.
5. Kiểm tra từng bảng, hình và nhận định truy ngược được về nguồn. Bàn giao báo cáo tổng hợp và danh mục kiểm toán, không sửa hồ sơ lịch sử.

Phân tích Privacy–Utility, backend và giao diện nằm ngoài bước này.
