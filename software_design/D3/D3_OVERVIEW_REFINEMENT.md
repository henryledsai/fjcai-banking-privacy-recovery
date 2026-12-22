# Tổng quan · các thay đổi D3

- Mười phương pháp Geographic B4 được xếp theo trung bình Raw. Mỗi hàng có chấm tròn Raw, hình thoi Full V1 và đoạn nối. Tách nhẹ theo chiều dọc để phân biệt hai giá trị gần bằng nhau. Chỉ đọc vị trí ngang. Không dùng thanh có gốc bị cắt. Đường đứt tại 0,5 là tham chiếu ROC-AUC.
- Trục mặc định theo miền quan sát có đệm. Nút Trục 0–1 đổi sang toàn miền. Tooltip và bảng ghi trung bình, SD mẫu và Δ Full−Raw, tính trước làm tròn. AUC không phải phần trăm riêng tư.
- Sau khi ẩn một chuỗi, nút chuỗi duy nhất còn lại bị vô hiệu hóa. Bấm chuỗi ẩn hoặc Đặt lại để khôi phục. Áp dụng cho cả LR và HGB.
- Nhãn trạng thái mở bằng click hoặc bàn phím. Mã gốc và phiên bản giữ trong dữ liệu. Trình chiếu ẩn menu, tăng cỡ tiêu đề trang 34 px, tiêu đề hình 21 px, nhãn trục 14 px, chú thích và tooltip 15 px trên desktop. Escape để thoát.
- Kết luận trong khối phát hiện lấy số trường Full từ schema Geographic đã đối chiếu với ma trận phát hành, A từ controlled, số cặp giảm từ outer và thay đổi trung bình churn từ CI theo mô hình. Cả LR và HGB đều có độ lớn thay đổi trung bình dưới 0,0005. Không suy ra tương đương. Phơi lộ trực tiếp và suy luận số dư bị chặn nguồn giữ hai mẫu số riêng.

Nguồn C6 gồm project_overview, six_attribute_evaluation, v1_benchmark, modular_pipeline_architecture, v1_vs_v2, direct_balance_exposure và residual_privacy_assessment.
