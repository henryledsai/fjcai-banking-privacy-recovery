# D5 · Đề xuất Privacy–Utility

**Chưa phê duyệt, chưa triển khai.** Đề nghị phát triển riêng /privacy-utility/ sau khi nghiệm thu D4.

1. Tách ba phạm vi nghiên cứu bằng tab. C1–C2 đối chiếu Full−Raw trên test tái dựng, C3–C4 chỉ validation, C5.2 so sánh A−Full trên các outer fold ghép cặp.
2. Mặc định xem C5.2. Mở rộng đồ thị địa lý và churn từ Tổng quan. Cho lọc LR/HGB, repeat, fold và xem bảng số gốc, CI và nguồn.
3. Phân biệt thay đổi biểu diễn với thay đổi ngưỡng quyết định. Hiện FP/FN, tác động trên 1.000 lượt và các tỷ lệ chi phí đúng operational_cost. Không tự gán đơn vị tiền hoặc biên tương đương.
4. Đặt nhắc nhở rằng churn là tác vụ hồi cứu. Không ghép churn của 20 trường với controlled balance 18 trường. Giữ riêng kết quả C5.3.
5. Nghiệm thu bằng đối chiếu CSV, kiểm chiều hiệu, quy tắc lọc, số cặp, tính toàn vẹn nguồn, responsive và trình chiếu offline.

Dự toán 4–6 ngày công cho một người. Không mở thực nghiệm, không bổ sung backend hoặc mô hình. Không tự động chuyển sang D5 hay D6.
