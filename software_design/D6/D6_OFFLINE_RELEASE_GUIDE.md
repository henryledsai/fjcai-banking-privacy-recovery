# Hướng dẫn nhanh · BankPrivacy Lab 1.0.0

Chọn BANKPRIVACY_LAB_v1.0.0_PORTABLE.zip khi trình bày. Gói FJCAI2027_D6_FINAL_DASHBOARD_REVIEW.zip bổ sung mã nguồn, lockfile, kiểm thử, ảnh và hồ sơ D6. Mỗi gói có manifest.json ở gốc và tệp .zip.sha256 bên ngoài. Manifest không tự băm chính nó. SHA-256 của ZIP bao gồm manifest.

Kiểm tra tệp tại thư mục chứa ZIP trước khi giải nén.

~~~powershell
Get-FileHash -Algorithm SHA256 .\BANKPRIVACY_LAB_v1.0.0_PORTABLE.zip
Get-Content .\BANKPRIVACY_LAB_v1.0.0_PORTABLE.zip.sha256
~~~

Sau khi giải nén, dùng PowerShell tại gốc có manifest.json để đối chiếu tệp.

~~~powershell
$index = Get-Content -Raw -Encoding UTF8 .\manifest.json | ConvertFrom-Json
foreach ($entry in $index.files.PSObject.Properties) {
  if ((Get-FileHash -LiteralPath $entry.Name -Algorithm SHA256).Hash -ne $entry.Value.sha256) { throw $entry.Name }
}
Set-Location dashboard
.\Start-Dashboard.ps1
~~~

Máy cần sẵn Node.js và trình duyệt. Không cần Internet để xem. Mở http://127.0.0.1:4173/ rồi chọn Trình chiếu. Nhấn Escape để đóng hộp thoại đang mở hoặc thoát trình chiếu. Chạy .\Stop-Dashboard.ps1 từ dashboard để dừng. Xem D6_WINDOWS_DEPLOYMENT_GUIDE.md nếu cổng bận hoặc script bị chặn.

Gói chứa dữ liệu tổng hợp và hash tham chiếu. Các tệp lịch sử nằm ngoài gói. Không cần tìm hoặc chép dữ liệu từng dòng để sử dụng.
