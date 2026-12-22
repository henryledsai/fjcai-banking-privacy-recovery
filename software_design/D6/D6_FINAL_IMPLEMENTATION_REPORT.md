# BankPrivacy Lab v1.0.0 · Bàn giao D6

**A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation**

Phiên bản phần mềm 1.0.0 dùng kết quả C6.1.0 — PASS_WITH_LIMITATIONS. Sản phẩm chạy trên máy cục bộ để trình bày, tra cứu và kiểm tra bằng chứng tổng hợp. Phiên bản phần mềm không thay đổi trạng thái khoa học.

## Mốc ban đầu

Bản D5 0.5.0 có sáu màn hình nội dung và một khung. Trước khi sửa, 306 tệp khớp manifest D5. SHA-256 ZIP D5 là a46cf9e45bae788ecba98070dbee90506f72f99a1ac0c4008a64752727a97250. Không ghi đè các gói D1–D5.

## Các màn hình

| Màn hình | Đường dẫn | Chức năng nghiệm thu |
|---|---|---|
| Tổng quan | / | Quy mô, biểu đồ B4 và C5.2, phơi lộ và suy luận kiểm soát |
| Kiến trúc | /pipeline/ | Tám trách nhiệm, so V1 và A, ma trận trường |
| So sánh mô hình | /benchmark/ | Lọc, xếp theo ước lượng điểm, CI, độ ổn định, dữ liệu tổng hợp |
| Suy luận thuộc tính | /inference/ | Sáu đích, schema, seed, đối chứng B4 và nguồn rủi ro riêng |
| Privacy–Utility | /privacy-utility/ | 30 điểm, CI, ablation, nhóm và chi phí |
| Rủi ro còn lại | /residual-risk/ | Sáu nhiệm vụ, phơi lộ, kiểm soát, proxy, token |
| Phương pháp và kiểm toán | /methodology/ | Lịch sử, phân hoạch, mô hình, quy trình, từ điển, cảnh báo |

## Kiến trúc phần mềm

Next.js xuất tĩnh chín trang kể cả trang hệ thống. React xử lý bộ lọc trên máy. ECharts SVG và bảng HTML dùng tài nguyên cục bộ. Node chỉ đọc out qua loopback. Không có API nghiên cứu, database, telemetry ứng dụng, huấn luyện, suy luận trực tiếp hay dữ liệu từng khách hàng.

scripts/import.mjs kiểm dữ liệu, scripts/audit.mjs tạo catalog và thông tin phương pháp. src/features/methodology chứa trang mới và hộp thoại dùng chung. Phần mềm không phụ thuộc vào thư mục nghiên cứu để xem bản dựng sẵn. Tệp history-index.json là trích lục năm hash nguồn. Bản review có đủ dữ liệu tổng hợp cần cho build.

Đã cập nhật tài liệu định hướng. Dừng tại D6 để chủ đề tài nghiệm thu. Chưa chuyển sang Phase E, chưa soạn báo cáo tốt nghiệp hoặc slide.
