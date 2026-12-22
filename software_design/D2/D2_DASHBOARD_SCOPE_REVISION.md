# D2 · Quyết định phạm vi ngày 22/12/2026

**BankPrivacy Lab — Interactive Research Dashboard**

A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation

Sản phẩm là frontend nghiên cứu chạy cục bộ, đọc snapshot C6.1.0 — PASS_WITH_LIMITATIONS. Mục đích là giúp hội đồng truy vấn các kết quả đã kiểm toán và nhận biết điều kiện so sánh.

| Đề xuất D1 lịch sử | Quyết định D2 hiện hành |
|---|---|
| FastAPI, phiên, worker, SQLite và registry dịch vụ | Next.js static export, snapshot được kiểm khi build |
| Demo bảo vệ và khả năng suy luận | Chỉ hiển thị bằng chứng có sẵn và thống kê mô tả có nguồn |
| Tám màn hình, nhiều chế độ | Bảy route, chỉ Tổng quan hoàn chỉnh trong D2 |
| API, triển khai backend theo D2 cũ | Hủy kế hoạch triển khai cũ. D3 mới chờ phê duyệt riêng |

Không upload, đăng nhập, quản lý người dùng, dữ liệu khách hàng, pipeline live, suy luận, fit, chấm test, Transformer forward, GPU, dịch vụ đám mây hoặc V3. Node chỉ phục vụ tệp tĩnh trong chế độ offline. Không gọi Python.

## Hiệu lực và bảo toàn

Đã đọc sáu tài liệu định hướng, 14 tài liệu D1 và 12 báo cáo C6. Cập nhật AGENTS.md, CODEX_START.md, PROJECT_SCOPE.md, THESIS_ROADMAP.md và README.md theo phê duyệt. Năm hash hướng dẫn tại thời điểm C6 trong audit.json là lịch sử, dự kiến khác sau cập nhật này. Không cập nhật ngược audit.json hoặc manifest. RESEARCH_FREEZE.md, D1 và toàn bộ thư mục nghiên cứu giữ nguyên. Các đề xuất phần mềm trong C6 và D1 chỉ để truy vết.

Mọi con số trình chiếu thuộc dữ liệu tổng hợp. Chưa có xác nhận độc lập. Cấm suy diễn mức độ đáp ứng yêu cầu bảo mật ngân hàng thực tế.
