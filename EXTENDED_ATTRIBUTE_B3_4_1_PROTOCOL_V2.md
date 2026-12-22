# B3.4.1 · Giao thức bổ sung V2 trước khi fit

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

Giữ tám mô-đun và [giao thức B3.4](EXTENDED_ATTRIBUTE_B3_4_PROTOCOL.md). Đây là ngoại lệ kỹ thuật được duyệt sau khi xem kết quả các nhánh khác và phát hiện 10 lượt LBFGS chạm giới hạn 1.000 vòng. Mười lượt này chưa được chấm test. Xác minh bằng khóa thất bại, hồ sơ hội tụ, audit, danh sách đã khóa trước test và sự vắng mặt của dự đoán cũ. Không lựa chọn cấu hình theo điểm test.

## Phạm vi đóng

| Họ | Đích | Pooling | Điều kiện | Seed |
|---|---|---|---|---|
| ViDeBERTa | married | First | Raw | 43, 44 |
| ViDeBERTa | married | Mean | Raw | 42, 43, 44 |
| ViDeBERTa | married | Mean | Full | 42 |
| ViDeBERTa | occupation | Mean | Raw | 42 |
| XLM-R | occupation | First | Raw | 42, 43, 44 |

Nếu tập khóa khác bất kỳ nguồn nào, dừng toàn bộ trước fit. Chỉ thay max_iter từ 1.000 lên 5.000 để cho phép LBFGS tiếp tục tìm nghiệm trên cùng hàm mục tiêu, theo tiền lệ [mDeBERTa V2](MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md). Không áp dụng thay đổi cho 134 probe cũ. Tạo pipeline mới từ khởi tạo mặc định, StandardScaler và LogisticRegression FP64, LBFGS, L2 mặc định, C=1, tol=10⁻⁴, intercept, random_state theo seed, không class_weight hoặc warm_start. Không điều chỉnh phân phối lớp. Một tiến trình fit mỗi lần trên CPU với tối đa bốn luồng như B3.4. Đọc khối FP32 bằng memory map, kiểm tra RAM và đĩa, giải phóng sau mỗi lượt. Không nạp encoder hoặc tạo vector.

## Nguồn và khóa

Dùng năm ma trận 80.000 × 768 của B3.4 theo đúng họ, đích, pooling, Raw chung seed hoặc Full seed 42. Kiểm tra SHA-256 từng khối và toàn ma trận, kiểu, hữu hạn, thứ tự row_index, split, schema, nhãn, phiên bản tokenizer, checkpoint và hash luồng ID theo manifest đã kiểm toán. Giữ 13 trường từng đích, không đưa nhãn vào chuỗi. Giữ bốn mã 0–3 và 10 chuỗi nghề NFC đúng thứ tự B3.3. Khóa [cấu hình và hash](runs/extended_attribute_b3_4_1_recovery/locked_protocol_v2.json) kèm UTC trước fit. Tách kết quả mới khỏi thư mục gốc.

Fit trên 48.000 dòng train. Xác minh tham số hữu hạn, cảnh báo, số vòng, thứ tự lớp, 16.000 dòng validation, xác suất hữu hạn trong [0,1], tổng mỗi dòng lệch không quá 10⁻⁶. Khóa đồng thời các pipeline đạt và xác suất validation trước khi mở bước chấm 16.000 dòng test mỗi lượt. Không có ngưỡng đa lớp. Lỗi ma trận, cảnh báo hội tụ hoặc sai kiểm tra thì lưu bằng chứng, dừng nhánh liên quan, tiếp tục các nhánh độc lập. Không tăng trần lần nữa.

## Chỉ số và bất định

Argmax hòa chọn mã đầu. Chính là Macro F1 đủ lớp, chia cho 0 trả 0. Phụ gồm weighted F1, accuracy, balanced accuracy, macro precision/recall, ROC-AUC OvR macro, log loss, precision/recall/F1/AUC từng lớp, support, phân phối dự đoán, ma trận và mức tập trung. Không loại điểm thấp. Tái tính từ xác suất lưu với sai số tuyệt đối tối đa 10⁻¹².

Chỉ bổ sung cặp đủ hai vế. Dùng lại xác suất cũ, cùng nhãn, dòng và thứ tự lớp. Full − Raw cho Macro F1 và OvR macro. Bootstrap ghép cặp 2.000 lần theo [B3.3](EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md), default_rng(SeedSequence([seed,3])), lấy có hoàn lại đúng số dòng theo mã lớp tăng dần, cùng chỉ số hai vế. CI percentile tuyến tính 2,5% và 97,5%, kiểm tra lại độc lập, không refit, không đổi ngưỡng. Không thay 63 CI chính và 39 CI phụ cũ. Trung bình và SD mẫu qua seed. CI mô tả riêng lẻ có điều kiện trên probe đã fit, chưa hiệu chỉnh đa so sánh. Các seed có mẫu trùng. Không suy ra tương đương hoặc bảo đảm riêng tư. Chỉ hợp nhất đủ 144 khi mọi kiểm tra đạt.
