# BankPrivacy Lab 0.4.0 · Kiểm thử D4

Đạt trên Windows với Chrome qua Playwright. Chạy Test-Dashboard.ps1 trong dashboard. Nhật ký của lần chạy cuối ở dashboard/output/d4-tests.log. Ảnh ở dashboard/output/d4/inference và dashboard/output/d4/regression.

| Hạng mục | Kết quả |
| --- | --- |
| Import C6.1.0 | 13/13 tệp đạt đối chiếu |
| TypeScript strict, ESLint | Đạt cả hai |
| Vitest | 16/16 bài trong 3 tệp |
| Next production và static export | Thành công, có out/inference/index.html |
| Hồi quy | Đạt điều hướng, tương tác và bố cục Tổng quan, Pipeline, Benchmark. 23 ảnh |
| Suy luận thuộc tính | Đạt 6 đích, 18 tổ hợp đích và seed riêng lẻ, chế độ tất cả, URL, bàn phím, bảng chi tiết, tooltip, nhãn, phóng to và đổi kích thước |
| Giao diện | 13 ảnh gồm sáu trang ở chiều rộng 1536, sáng và tối 1920 × 1080, laptop 1366 × 768, 1280 × 720, trình chiếu, phóng to và mobile 390 × 844. Không phát hiện tràn ngang toàn trang |
| Offline | Trang tĩnh chạy qua loopback khi chặn yêu cầu ngoài máy trong trình duyệt |
| Kiểm tra phiên đang chạy | HTTP 200 trên cổng 4173. Liên kết Nhóm số dư với seed 42 hiển thị 10 phương pháp, 20 kết quả, 10 cặp và biểu đồ SVG |

Đã sửa lỗi bảng C5.3 làm rộng cột trên mobile và tooltip ẩn giữ vị trí sau khi thu cửa sổ. Kiểm tra lại sau khi rê chuột rồi thu từ desktop xuống 390 px đã đạt.

Đối chiếu nguồn, schema và Research Freeze được ghi riêng trong D4_SCIENTIFIC_DATA_AUDIT.md. Các kiểm tra trên dùng viewport mô phỏng, chưa kiểm trên điện thoại thật, máy chiếu thật, trình đọc màn hình hoặc trình duyệt khác. Chưa thử ngắt mạng vật lý. Không chứng nhận WCAG hoặc tái lập thí nghiệm độc lập.
