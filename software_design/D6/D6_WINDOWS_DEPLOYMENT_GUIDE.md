# BankPrivacy Lab v1.0.0 · Windows

## Xem bản dựng

Chuẩn bị Windows có PowerShell, Node.js trong PATH và trình duyệt hiện đại. Phiên bản thực tế đã dùng là Node.js 26.13.0 và Google Chrome. Không kèm node.exe. Bản dựng sẵn dùng module chuẩn Node, không cần cài npm, Python, mô hình hoặc GPU. Cần quyền ghi vào thư mục dashboard để lưu thông tin phiên.

1. Đối chiếu ZIP với SHA-256 phát hành, giải nén toàn bộ vào thư mục ngắn. Tránh mở từ bên trong ZIP.
2. Tại thư mục dashboard, mở PowerShell và chạy lệnh bên dưới. Mặc định launcher yêu cầu Windows mở trình duyệt.

~~~powershell
node --version
.\Start-Dashboard.ps1
~~~

3. Mở http://127.0.0.1:4173/ nếu trình duyệt chưa hiện. Có thể dùng -NoBrowser hoặc -Port 4180 rồi mở đúng cổng. Khi launcher báo phiên đã chạy, sử dụng phiên đó hoặc dừng bằng script ở cùng thư mục.
4. Dừng phiên do launcher tạo.

~~~powershell
.\Stop-Dashboard.ps1
~~~

Nếu Windows chặn PowerShell, mở terminal trong dashboard, chạy node scripts/serve.mjs 4173 và tự mở URL. Giữ terminal trong khi dùng, Ctrl+C để dừng cách chạy này. Không thay đổi firewall hoặc execution policy. Không mở HTML trực tiếp qua file://. Chỉ out được phục vụ trên 127.0.0.1.

## Dành cho bản review

Khi cần build lại, cài phụ thuộc theo package-lock.json bằng npm ci trong dashboard. Cần npm và nguồn gói hoặc cache phù hợp. Chạy npm run build hoặc .\Build-Dashboard.ps1. Chạy .\Test-Dashboard.ps1 để kiểm tra bằng Chrome. Không cần thực hiện các bước này để trình chiếu. Bản portable không có bộ công cụ phát triển.
