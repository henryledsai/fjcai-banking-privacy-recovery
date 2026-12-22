# D3 · Đề xuất sau khi duyệt giao diện

**Chưa triển khai.** Đề nghị ưu tiên hai trang Kiến trúc bảo vệ dữ liệu và So sánh mô hình. Phần còn lại tiếp tục là khung cho tới khi được duyệt. Không khôi phục lộ trình dịch vụ D1.

1. Một ngày cho phản hồi thiết kế D2, kiểm khả năng đọc trên máy chiếu và khóa token. Xác định cỡ chữ, mật độ, ngôn ngữ nhãn và mặc định thu gọn sidebar.
2. Hai ngày cho sơ đồ tám trách nhiệm từ modular_pipeline_architecture.modules, bảng release và controlled. Hiển thị A chỉ chọn 17 nguồn, không token hoặc băm ID, nhánh kiểm soát số dư chặn nguồn trước dẫn xuất. Phân biệt 26/20/18. Chỉ giải thích chính sách.
3. Hai đến ba ngày cho benchmark B4. Chọn một đích, phương pháp, seed và điều kiện. Đọc v1_benchmark, six_attribute_evaluation, transformer_comparison. Chỉ so cặp cùng khóa, tách Macro F1 khỏi ROC-AUC. Tách 12 ablation và giữ dấu vết mDeBERTa V2, probe phục hồi.
4. Một ngày cho kiểm thử, ảnh responsive, kiểm tra projection và ZIP mới. Không bổ sung dữ liệu vi mô. Không thay đổi C6.

Nghiệm thu dự kiến bằng 8 vị trí đúng thứ tự, 360 khóa, 180 cặp, không so khác schema, không request ngoài loopback. Dự toán 6–7 ngày công một người, CPU thông thường, chưa bao gồm thời gian chờ duyệt. Chỉ bắt đầu khi có phê duyệt D3.
