# C4 · Giao thức đánh giá Candidate A

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

## Đăng ký trước fit

Khám phá hậu nghiệm trên validation của dữ liệu tổng hợp. C3 đã dùng cùng validation để ưu tiên A. Test lịch sử đã được quan sát. C4 không phải xác nhận độc lập. Mục đích duy nhất là phân loại churn hồi cứu, không có yêu cầu nối theo tên hoặc địa chỉ.

- H1. Candidate A có thể giảm khả năng phân biệt địa lý so với Full V1.
- H2. Candidate A có thể duy trì phần lớn khả năng phân biệt churn hồi cứu của Full V1.
- H3. Không phát hành tên, địa chỉ hoặc token tương ứng sẽ loại kênh liên kết trực tiếp qua hai trường này.

Không có biên tương đương, chi phí nghiệp vụ hay ngưỡng công nhận thành công. Không kết luận cho cả sáu thuộc tính hoặc khả năng triển khai.

## Điều kiện và ngân sách

Full, G1 (bỏ full_name, address) và G2 (bỏ age, gender, married, occupation) lấy đúng 36 bản ghi C3 đã kiểm toán. V2 là Candidate A bỏ đồng thời G1 và G2. Không phát hành cả hai nhãn, ID, digest, token và mapping. Danh sách cho phép rõ ràng, chỉ dẫn xuất từ nguồn còn lại sau bảo vệ. Giữ sáu trường phân đoạn và hoạt động chưa rõ công thức. So sánh từng ô phát hành với phép chiếu Full C3, kiểm tra độc lập việc thay sáu trường và nhãn, xác minh không gọi token hóa ở V2. Không điều chỉnh V1. Không đưa Raw lịch sử vào ma trận.

Seed 42, 43, 44 theo phân hoạch gốc. Chỉ nạp 48.000 train và 16.000 validation mỗi seed, giữ vị trí CSV cho nhiễu nhân Gaussian σ = 0,01 theo seed-and-field trên balance, monthly_ir, credit_sco, risk_score. Mỗi cấu hình có chung đầu vào cho TP.HCM so với nơi khác và exit. Fit riêng từng nhãn. Dùng evaluation.make_model với một luồng CPU, fit tiền xử lý trên train. LR LBFGS, C=1, tối đa 1.000 vòng. HGB 150 vòng, 15 lá, learning rate 0,08, L2=1, không early stopping. Giữ các mặc định và mã hóa C3. Không tối ưu. Giới hạn 12 lần fit mới, một lần mỗi khóa V2, không fit lại đối chứng. Không GPU, Transformer, test hay C5.

## Phân tích đã định

Chọn ngưỡng validation theo evaluation.choose_threshold, cực đại balanced accuracy trên các ngưỡng ROC và 0,5, xét hòa theo isclose, ưu tiên gần 0,5 rồi nhỏ hơn. Lớp dương khi xác suất ≥ ngưỡng. ROC-AUC chính. AP, PR-AUC hình thang, accuracy, precision, recall, F1, balanced accuracy, Brier, log loss, FP, FN, TP, TN, tỷ lệ dự đoán dương và ngưỡng là phụ. Chỉ số phụ thuộc ngưỡng có thể lạc quan. Accuracy và tỷ lệ dương đối chứng lấy từ bốn số đếm.

Báo điểm tuyệt đối và hiệu trong từng seed, trung bình và SD mẫu trên ba seed. Hiệu trái trừ phải cho V2/Full, V2/G1, V2/G2, G1/Full, G2/Full. Giảm AUC địa lý và tăng AUC churn là hai hướng mong muốn. Tương tác mô tả V2 − G1 − G2 + Full trong mỗi ô đủ bốn vế, không suy nhân quả. Không gộp điểm, không kiểm định mới. Với churn, tính thêm V2 ở ngưỡng Full, tách bước đổi điểm ở cùng ngưỡng và bước đổi ngưỡng trên điểm V2. Chỉ đếm quyết định đổi lớp nếu có xác suất hai vế tương thích theo dòng. Không nội suy từ ma trận nhầm lẫn.

## Điều kiện dừng

Sai khóa chung hoặc dấu vân tay chung thì dừng toàn bộ. Nếu sai schema, dòng, phép chiếu, rò nhãn, thiếu đối chứng, lỗi hội tụ hoặc xác suất không hợp lệ thì lưu lỗi và dừng phần bị ảnh hưởng. Không thay solver, tham số, danh sách hay bù lượt fit. Thiếu seed thì không báo trung bình ba seed cho nhóm đó. Chỉ sửa lỗi kỹ thuật trong mã mới, ghi nhận thay đổi. Lưu mô hình và xác suất validation cục bộ, chỉ đóng gói dữ liệu tổng hợp.
