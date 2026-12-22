# Tổng quan nghiên cứu

Mở / trên localhost. Thanh trên cho phép thu gọn điều hướng, đổi sáng/tối và trình chiếu. Trạng thái C6.1.0 — PASS_WITH_LIMITATIONS luôn nằm cạnh tiêu đề Tổng quan. Tên đề tài lấy từ project_overview.

1. Dải KPI trình bày 80.000 bản ghi tổng hợp, 26 thuộc tính, 8 mô-đun, 10 phương pháp từ 6 họ, 6 đích, 360 tổ hợp B4 và 180 cặp đối chứng.
2. B4 so ROC-AUC Geographic của Raw và Full V1. Trục thu phóng từ 0,49 để đọc chênh lệch nhỏ. Xem số thay vì suy diễn tỷ lệ từ chiều dài thanh. Di chuột xem mean ± sample SD. Mở bảng để đọc số sáu chữ số thập phân.
3. C5.2 dùng 41.010 dòng đủ điều kiện. Mỗi điểm là một cặp V1/A theo lần lặp và outer fold của LR hoặc HGB. Trục ngang là thay đổi AUC địa lý, trục dọc là thay đổi AUC churn. Điểm bên trái có Δ địa lý âm. Phía trên đường 0 có Δ churn dương. Chọn chú giải để ẩn một chuỗi hoặc hiện lại. Bảng chi tiết có AUC, hiệu, CI 95% và từng fold.
4. 30/30 cặp có Δ địa lý âm. Khoảng của hiệu churn chứa 0, chưa xác nhận tương đương. C5.3 giữ nhóm số dư 99,7456% lượt khi phát hành 20 trường. HGB đạt 0,934991 AUC nhóm số dư trên 18 trường sau khi chặn nguồn. Đây là hai bài toán riêng, không đo khôi phục số dư chính xác.
5. Dòng thời gian tách bài báo gốc, tái dựng, benchmark mở rộng, chẩn đoán, validation, độ bền nội bộ và kiểm toán. Khối cuối ghi hạn chế và bảy cảnh báo CI.

Các trang /pipeline/, /benchmark/, /inference/, /privacy-utility/, /residual-risk/, /methodology/ có tên và trạng thái Đang phát triển. Không hiển thị dữ liệu thay thế.
