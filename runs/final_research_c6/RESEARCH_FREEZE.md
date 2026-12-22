# RESEARCH FREEZE · C6.1.0

**A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation**

Khóa phạm vi nghiên cứu tại 2026-12-21T15:25:35.539018+00:00 UTC. Kiểm toán đạt trong phạm vi nguồn đã lưu, có cảnh báo thống kê phụ. Đây là mốc phiên bản và kiểm tra SHA-256, không đặt thuộc tính chỉ đọc lên các tệp lịch sử.

## Phạm vi được công nhận

- Bản thảo giữ nguyên. Tái dựng LR/HGB có 60 fit, 108 dòng chỉ số và 47/122 ô khớp. Không nhận là mã gốc.
- B4 có 360 tổ hợp chính thức trong benchmark nội bộ, 180 cặp, 12 ablation monthly_ir riêng. Sáu họ, mười phương pháp, sáu đích. Fine-tuning chẩn đoán, pilot và fit lỗi không được cộng vào ma trận.
- C1–C2 phân tích lại kết quả, C3 có 126 cấu hình, C4 có 48 cấu hình validation. C5.1 là kiểm toán thiết kế. C5.2 có 120 fit và 60 cặp, giảm AUC địa lý 30/30, chưa chứng minh churn tương đương. C5.3 có 150 fit và 30 điểm địa lý dùng lại. A giữ nhóm số dư 99,7456% lượt, HGB khi chặn nguồn đạt AUC 0,934991. Không ghép số dư 18 cột với churn 20 cột.
- C6 chỉ tổng hợp và kiểm toán. Không huấn luyện, chấm test, chạy encoder, tạo embedding hoặc thay đổi chính sách.

## Ngoại lệ và giới hạn

Giữ trần 5.000 vòng đã duyệt cho mDeBERTa V2 và 10 probe phục hồi B3.4.1 ở ViDeBERTa/XLM-R. Không xóa các thất bại gốc. Giữ dấu vết giả định RNG và ngoại lệ hậu nghiệm. C6 chỉ đọc riêng bản DOCX được cho phép ngoài thư mục dự án.

Bộ sinh và niên đại biến chưa đủ bằng chứng. Không có xác nhận độc lập, biên tương đương, bảo đảm DP hoặc chi phí ngân hàng thật. Sáu ECE và một Spearman có CI phụ lệch khỏi điểm, không dùng làm bằng chứng xác nhận. Chỉ địa lý có so sánh trực tiếp V1–A trong sáu thuộc tính và phải tách từng pha.

## Bảo toàn

Giữ nguyên DOCX, CSV nguồn, split indices, mã thực nghiệm, giao thức, báo cáo, dự đoán, mô hình, checkpoint và manifest lịch sử. Hồ sơ C6 gồm reports, data, dashboard, figures, audit và manifest.json trong runs/final_research_c6. Bảng audit/historical_hashes.json tại máy ghi 6631 dấu vân tay trước và sau C6. SHA-256 của bảng là 9dfef0af4db98c4f059044a6b7987e89ac55592146bbf779f6a6dc74aca1b6a5. Bản DOCX có SHA-256 b632aac86e3cea69751fab739295a679ea7ee12e999e3e0d4971f1ece8958029. ZIP đánh giá chỉ chứa tổng hợp và chỉ mục. Không tự dọn tệp, sửa kết quả hoặc thay đổi lịch sử.

## Mở lại và phần việc còn lại

Chỉ mở lại nghiên cứu khi có phê duyệt riêng của chủ nhiệm cho câu hỏi, bằng chứng lỗi hoặc nguồn mới, ngân sách và giao thức. Ghi rõ tác động, khóa trước tham số, phân hoạch và tiêu chí dừng, cấp phiên bản và thư mục mới, giữ nguyên mốc này. Đính chính nếu có phải dẫn được tới kết quả bị ảnh hưởng. Không khởi động lại fit do thiếu tệp.

Phase D chờ duyệt. Công việc còn lại gồm kiểm toán tám mô-đun, thiết kế dịch vụ cục bộ, quản lý thực thi, giao diện, kiểm thử, demo, viết luận văn, đối chiếu tiêu chí trường và chuẩn bị bảo vệ. Không có phê duyệt triển khai phần mềm trong C6.
