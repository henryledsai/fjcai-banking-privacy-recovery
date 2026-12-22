# BankPrivacy Lab · Windows PowerShell

## Xem ngay

Mở PowerShell trong thư mục dashboard của dự án hoặc bản ZIP đã giải nén. Bản dựng out có sẵn. Chỉ cần node.exe trong PATH để xem offline. Không cần npm install để mở bản dựng. Không mở HTML trực tiếp.

~~~powershell
.\Start-Dashboard.ps1
~~~

Lệnh mở trình duyệt tại http://127.0.0.1:4173/ và giữ tiến trình phục vụ tệp cục bộ. Dùng -NoBrowser nếu chỉ muốn in địa chỉ. Nếu cổng bận, dùng -Port 4180. Để dừng đúng tiến trình đã tạo, chạy từ cùng thư mục.

~~~powershell
.\Stop-Dashboard.ps1
~~~

## Cài đặt hoặc phát triển

Môi trường kiểm thử Node 26.13.0 và npm 11.20.0. Chạy từng lệnh phù hợp, dừng phiên đang mở trước khi đổi chế độ hoặc build lại. Setup cần kết nối npm lần đầu để tải dependency theo lockfile và tạo lại out. Không chạy lại Setup khi chỉ trình chiếu.

~~~powershell
.\Setup-Dashboard.ps1
.\Start-Dashboard.ps1 -Mode Development
.\Stop-Dashboard.ps1
.\Build-Dashboard.ps1
.\Start-Dashboard.ps1 -Mode Production
~~~

Development kiểm dữ liệu và mở Next dev. Production build rồi phục vụ tĩnh. Offline mặc định dùng trực tiếp out. Nếu Windows chặn script tải về, chạy node scripts/serve.mjs trong terminal, mở http://127.0.0.1:4173/ và Ctrl+C để dừng. Không cần thay đổi chính sách máy. Không yêu cầu Python, database, GPU hay model.

## Kiểm tra

~~~powershell
.\Test-Dashboard.ps1
~~~

Playwright dùng Chrome đã cài. Nếu chỉ có Edge, đặt $env:BROWSER_CHANNEL='msedge' trước test. Bộ test tạo lại ảnh trong output/playwright. Kiểm SHA-256 của ZIP bằng Get-FileHash -Algorithm SHA256 và so với tệp .sha256 trước khi giải nén. Không build vào thư mục C6. Khi báo sai hash hoặc schema hãy dừng, dùng lại bản tổng hợp đã xác minh. Không phục vụ thư mục gốc qua server công cộng.

Chọn Trình chiếu để ẩn sidebar, Escape để thoát. Dùng F11 nếu cần toàn màn hình. Chọn Raw, Full V1 hoặc LR, HGB ở chú giải. Mở bảng chi tiết để xem chữ số và CI. Đổi theme ở thanh trên. Sáu trang khác đang phát triển.
