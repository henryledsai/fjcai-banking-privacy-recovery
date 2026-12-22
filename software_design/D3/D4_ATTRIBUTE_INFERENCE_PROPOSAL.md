# D4 · Đề xuất Suy luận thuộc tính

**Chờ phê duyệt riêng. Chưa triển khai.** Chỉ đề xuất mở /inference/ với bảng tổng hợp có sẵn.

1. Lập từ điển cho sáu đích dựa trên six_attribute_evaluation.schemas, v1_benchmark và báo cáo C6. Hiện nhãn, nguồn cần chặn, phép biến đổi, schema, metric và baseline đúng giao thức.
2. Trình bày B4 theo từng đích, cùng phương pháp và seed. Tách nhị phân và đa lớp. Dùng điểm, SD và CI như đã lưu, không áp một ngưỡng rủi ro chung.
3. Dành vùng riêng cho C5.3 controlled từ residual_privacy_assessment và direct_balance_exposure. Giải thích tái dùng địa lý và hai cơ chế liên quan số dư. Không trừ B4 với C5.3.
4. Thêm chú giải provenance, cảnh báo và liên kết đến bộ lọc tương ứng tại /benchmark/. Thiếu dữ liệu thì nêu thiếu, không mô phỏng điểm.
5. Nghiệm thu bằng đối chiếu nguồn, kiểm sáu đích, ánh xạ metric và giới hạn, ảnh trình chiếu, dark, mobile, offline và ZIP.

Ước tính 4–6 ngày công một người sau khi duyệt, CPU thông thường. Không mở lại thực nghiệm, không dự đoán từng khách hàng, không thêm backend hoặc database.
