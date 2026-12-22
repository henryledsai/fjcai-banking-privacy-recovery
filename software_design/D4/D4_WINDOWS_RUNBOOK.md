# BankPrivacy Lab D4 · Hướng dẫn Windows

## Xem trang Suy luận thuộc tính

Địa chỉ mặc định là http://127.0.0.1:4173/inference/. Nếu dashboard đang chạy, mở liên kết này và nhấn Ctrl+F5 để bỏ bản giao diện cũ. Có thể vào thẳng nhóm số dư bằng http://127.0.0.1:4173/inference/?target=Balance%20Group&seed=42.

Từ thư mục dashboard của dự án hoặc ZIP đã giải nén, chạy PowerShell khi cần khởi động lại.

~~~powershell
.\Start-Dashboard.ps1 -NoBrowser
Start-Process 'http://127.0.0.1:4173/inference/'
~~~

Bản dựng out có sẵn, chỉ cần node.exe trong PATH để xem. Không chạy Setup khi chỉ trình chiếu. Nếu cổng bận dùng -Port 4180 và đổi số cổng trên URL. Nếu Windows chặn script tải về, chạy node scripts/serve.mjs rồi mở địa chỉ trong trình duyệt. Dừng tiến trình này bằng Ctrl+C. Không mở HTML qua file:// và không phục vụ thư mục gốc hay evidence.

## Trình diễn

- Chọn Geographic, thử seed 42–44 và Tất cả. Rê chuột vào điểm, mở bảng bằng Enter, kiểm Δ. Nhấn liên kết phương pháp để xem lại trong Benchmark.
- Chọn Gender để giải thích vì sao chặn tên. Chọn Mã hôn nhân để đối chiếu accuracy với balanced accuracy và xem thống kê theo lớp. Chọn Occupation để phân biệt encoder với LR/HGB.
- Chọn Balance Group. Tìm hai trường bị chặn trong ma trận. Phân biệt tỷ lệ giữ nhóm, khả năng phân biệt nhóm và bài toán khôi phục chính xác. Dữ liệu Candidate A bên dưới không thay đổi theo seed B4.
- Bật trình chiếu để tăng cỡ chữ, Escape để thoát. Phóng to biểu đồ ngay trong trang. Mở các bảng chi tiết khi cần đọc chính xác.

## Bảo trì

~~~powershell
.\Stop-Dashboard.ps1
~~~

Lệnh trên dừng phiên do Start-Dashboard.ps1 tạo. Setup-Dashboard.ps1 dùng npm ci theo lockfile và build, lần đầu cần kết nối npm. Build-Dashboard.ps1 kiểm dữ liệu và xuất lại out. Test-Dashboard.ps1 kiểm dữ liệu, TypeScript, ESLint, Vitest, build và Playwright. Test mặc định dùng Chrome đã cài. Đặt $env:BROWSER_CHANNEL='msedge' nếu dùng Edge. Không cần Python, GPU, cơ sở dữ liệu hay model.

Kiểm hash ZIP bằng Get-FileHash -Algorithm SHA256 trước khi giải nén. Khi digest hoặc schema sai, dừng build. Đối chiếu bộ nguồn đã khóa, không chỉnh dữ liệu nghiên cứu.
