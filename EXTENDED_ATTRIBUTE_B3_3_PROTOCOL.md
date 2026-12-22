# B3.3 · Giao thức đánh giá chính thức LR/HGB

A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation

Phê duyệt B3.3 mở rộng [đề xuất](EXTENDED_ATTRIBUTE_B3_3_PROPOSAL.md) tới 12 đối chứng riêng ngoài 36 lượt chính. Giữ tám mô-đun và [giao thức B3.2](EXTENDED_ATTRIBUTE_B3_2_PROTOCOL.md). Khóa trước khi chấm test. [Khóa máy đọc](runs/extended_attribute_b3_3_official/locked_protocol.json) chứa đầy đủ thứ tự trường, nhãn, 24 ngưỡng, hash, phiên bản và liên kết từng mô hình. Kiểm tra khóa bằng locked_protocol.sha256.

## Nguồn và điều kiện mở test

Dùng đúng CSV 80.000 × 26, split_indices.csv và SHA-256 của B3.2. Giữ thứ tự 48.000 train, 16.000 validation, 16.000 test mỗi seed 42/43/44. Đối chiếu nguồn, manifest, hash mô hình và xác suất trước khi nạp. So Python, NumPy, pandas, sklearn với khóa pilot. Ghi thêm SciPy, joblib hiện tại vì khóa cũ không ghi hai phiên bản này. Kiểm tra schema, tham số và thống kê tiền xử lý train, classes_, xác suất validation (sai số tuyệt đối tối đa 10⁻¹²), ngưỡng trùng chính xác. Không fit lại. Chỉ mở test sau khi cả 48 đạt và khóa thành công.

## Thiết kế

- [Danh sách theo vị trí](runs/extended_attribute_b3_2/feature_sets.csv) là thành phần bắt buộc. Bên nhận thấy hai ứng viên khác. Loại đích trước tạo đặc trưng. Bỏ tên và token tên, giới tính, tuổi, khóa, nhãn địa lý và churn. Giữ cách cấp token địa chỉ theo train, vị trí nhiễu nhân σ=0,01 theo CSV, đệm nguồn đã loại như B3.2. Kiểm tra đổi nguồn đích không đổi đầu vào. Chỉ dự đoán trên các dòng test đã chỉ định.
- married dùng 13 trường, bốn mã danh nghĩa 0–3. occupation dùng 13 trường, 10 chuỗi NFC tăng dần Unicode trên train. Giữ nguyên thứ tự lớp B3.2, argmax hòa lấy mã nhỏ nhất. Chính là Macro F1 đủ K lớp. Phụ gồm weighted F1, accuracy, balanced accuracy, macro precision/recall, OvR AUC macro và từng lớp, log loss, precision/recall/F1/support từng lớp, ma trận và phân phối dự đoán. Chia cho 0 trả 0.
- balance dùng 12 trường, bỏ balance và balance_income_ratio. Nhánh phụ bỏ thêm monthly_ir còn 11 trường. Lớp 1 nếu balance gốc ≥ trung vị Raw train đã khóa theo seed lần lượt 30.984.223, 30.902.758, 30.760.456,5. Dự đoán dương khi p1 ≥ ngưỡng validation riêng. Chính là ROC-AUC. Phụ gồm accuracy, BA, precision, recall, F1, AP, PR-AUC hình thang, Brier, log loss, ma trận, tỷ lệ dự đoán dương và phân phối p1.
- Ba đối chứng theo train như pilot gồm đa số (hòa lấy mã đầu), vector prior (argmax hoặc p1 ≥ 0,5), một lượt rút lớp theo prior với default_rng([seed, chỉ số đích 0/1/2 theo thứ tự trên]). Hai đối chứng cứng dùng one-hot. So trong từng đích.

## Thống kê đã chọn

Theo [kế hoạch](EXTENDED_ATTRIBUTE_STATISTICAL_PLAN.md), báo cáo mô tả, không kiểm định, không p-value, không hiệu chỉnh hoặc tuyên bố xác nhận toàn họ. Khoảng 95% riêng từng cặp. Tách 18 cặp chính Full − Raw (thêm ΔOvR macro cho 12 cặp đa lớp), 12 cặp có − bỏ monthly_ir cùng điều kiện và 6 cặp Full − Raw khi bỏ. Hai nhóm sau dùng ΔAUC chính. Báo thêm hiệu BA, F1, Brier và log loss nhị phân tại quy tắc đã khóa.

Với mỗi seed và đích, default_rng(SeedSequence([seed,3])), 2.000 lượt. Theo mã lớp tăng dần, rút có hoàn lại đúng số dòng mỗi lớp thật bằng choice trên vị trí gốc. Dùng chung chỉ số hai vế và các mô hình. Không đổi lớp, fit hoặc chọn ngưỡng. Tính hiệu từng lượt, phân vị tuyến tính 0,025 và 0,975. Lưu cả chuỗi và đối chiếu 200 lượt đầu. Trọng số số lần xuất hiện tương đương lặp dòng, AUC tính nửa điểm khi hòa. Tái tính độc lập từ xác suất, dung sai tuyệt đối 10⁻¹² cho chỉ số và CI.

Báo trung bình ± SD mẫu ba seed cho điểm và hiệu, không gộp dòng, không trung bình cận. Các seed có thể trùng dòng test. Bất định có điều kiện trên mô hình đã fit và cơ cấu lớp. Khoảng chứa 0 không chứng minh tương đương. Hiệu nhỏ không chứng minh bảo vệ mạnh.

## Dừng và tiếp tục

Dừng nếu sai nguồn, khóa, phiên bản đã ghim, schema, tiền xử lý, thứ tự, ID, nhãn, ngưỡng, lớp thiếu/lạ, địa chỉ chưa biết, rò rỉ trực tiếp hoặc sai kiểm toán. Từ chối NaN, Inf, xác suất ngoài [0,1] hoặc tổng hàng lệch quá 10⁻⁶. Khóa tiến trình độc quyền. Lưu nguyên tử từng tệp dự đoán và từng khối bootstrap, kiểm tra lại trước khi tiếp tục. Chỉ sửa lỗi kỹ thuật trong mã mới, ghi nhận thay đổi, không sửa giao thức hoặc kết quả đã hoàn tất. Không sử dụng test để điều chỉnh. Không chạy encoder.
