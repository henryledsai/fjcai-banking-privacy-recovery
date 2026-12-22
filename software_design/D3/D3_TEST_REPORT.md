# Biên bản nghiệm thu D3

Windows, Node 26.13.0, Next.js 16.5.3, Vitest 4.1.12 và Chrome qua Playwright. Bản 0.3.0. Chạy Test-Dashboard.ps1, bằng chứng trong dashboard/output/d3-tests.log và dashboard/output/d3/.

| Phép kiểm | Kết quả |
|---|---|
| Kiểm JSON Schema và SHA-256 | 13/13 cặp đạt |
| TypeScript strict và ESLint | Qua, không báo lỗi |
| Vitest | Hai tệp, 12/12 qua |
| Next build, static export | Đủ bảy route ứng dụng và trang lỗi của framework |
| Playwright | Qua các thao tác và kiểm request chỉ trong origin thử nghiệm |

Unit test gồm module và thứ tự, danh mục trường, số khóa và cặp, CI theo dấu và số lượt, mọi đích với từng seed, mean/SD, Δ và giới hạn thang biểu đồ. Kiểm URL không hợp lệ, lọc pooling, sort, pagination, N/A, CSV và khóa chuỗi cuối.

Trình duyệt đã thử chuyển trang, legend, trục 0–1, tooltip, popover, Escape, cả ba chế độ pipeline, tám panel, công thức, bộ lọc và tìm tên trường. Benchmark đã thử 18 tổ hợp đích × seed, reload URL, sắp Δ, ẩn và khôi phục phương pháp, lọc Raw, LR không pooling, số cột heatmap, 30 CI của đích mặc định, trang thứ hai và tải xuống CSV PhoBERT gồm 12 dòng. Bốn route sau vẫn hiển thị trạng thái đang phát triển.

Đã xem ảnh và chỉnh chiều cao bộ lọc laptop, mật độ nhãn, cỡ chữ trình chiếu, đường dẫn đến biểu đồ và cách nhóm CI theo phương pháp. Ba độ phân giải trình chiếu 1366×768, 1536×864 và 1920×1080. Kiểm bề rộng trang, kích thước SVG theo container và biên nhãn, gồm viewport 390×844. Các bảng nhiều cột cuộn trong vùng riêng. Ảnh full-page có thể cao hơn viewport. Màn hình thấp cần cuộn hoặc chọn Xem biểu đồ.

Giới hạn kiểm thử gồm Chrome desktop mô phỏng viewport, chưa thử máy chiếu vật lý hay trình duyệt điện thoại thật. Chặn kết nối ngoài từ trang thử, không thay đổi cấu hình mạng hệ điều hành.
