# BankPrivacy Lab · D3

A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation

Bản frontend 0.3.0, nghiên cứu C6.1.0 — PASS_WITH_LIMITATIONS. Giao diện chính tiếng Việt. D3 giữ nhận diện D2 và bổ sung hai trang tương tác dựa trên kết quả đã lưu.

| Route | Chức năng |
|---|---|
| / | Đồ thị điểm Raw/Full, phân tán C5.2, kết luận và giới hạn |
| /pipeline/ | Ba chế độ xem chính sách, tám trách nhiệm, chi tiết và ma trận |
| /benchmark/ | Lọc theo URL, so sánh, CI theo seed, độ ổn định, heatmap và CSV |
| /inference/, /privacy-utility/, /residual-risk/, /methodology/ | Khung Đang phát triển |

## Tổ chức mã

- scripts/import.mjs kiểm byte đầu vào, schema và version. scripts/research.mjs đối chiếu số tổng hợp. scripts/project.mjs tạo hai projection mới theo danh sách khóa đóng. Tệp gốc chỉ đọc.
- src/components/charts/paired.tsx dùng chung cho trang chủ và benchmark. Theme và Presentation truyền qua context của shell. CSS riêng ở styles/d3.css.
- features/pipeline tách nội dung giải thích và UI. KaTeX dựng công thức từ chuỗi cố định cục bộ. features/benchmark/model.ts giữ logic lọc, tính toán và xuất. views.tsx chứa các chế độ xem chi tiết. useSearchParams đọc URL trong Suspense của App Router. Không cần API.
- Tệp out là bản static export. Chỉ thư mục này được phục vụ. Không đóng gói node_modules hoặc .next. Bản sao evidence chỉ dùng khi build ngoài dự án gốc. Kèm mã nguồn, lockfile, báo cáo, ảnh và log đã bỏ đường dẫn máy.

Không có cơ sở dữ liệu, backend ứng dụng, upload, pipeline live hay suy luận trực tiếp. Không tái chạy nghiên cứu. Tài liệu D2 là hồ sơ phiên bản cũ. D4 chỉ là đề xuất.
