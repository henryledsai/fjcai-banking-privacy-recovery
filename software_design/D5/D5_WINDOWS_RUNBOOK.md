# BankPrivacy Lab 0.5.0 · Windows

## Mở bản có sẵn

Khi máy chủ đang chạy, mở [Privacy–Utility](http://127.0.0.1:4173/privacy-utility/) hoặc [Rủi ro còn lại](http://127.0.0.1:4173/residual-risk/). Nếu thấy giao diện cũ hãy nhấn Ctrl+F5.

Để sử dụng ZIP trên máy khác, đối chiếu Get-FileHash -Algorithm SHA256 với tệp .zip.sha256 rồi giải nén toàn bộ. Cần node.exe trong PATH. Bản out đã gồm phông chữ, dữ liệu và JS cục bộ. Từ thư mục dashboard trong PowerShell, chạy khi chưa có phiên.

~~~powershell
.\Start-Dashboard.ps1 -NoBrowser
~~~

Nếu cổng bận, thêm -Port 4180 và thay cổng trong URL. Nếu PowerShell chặn script tải về, có thể chạy node scripts/serve.mjs 4173 rồi Ctrl+C khi kết thúc. Không mở bằng file://. Chỉ phục vụ out, không phục vụ thư mục evidence.

## Kịch bản nghiệm thu

1. Chọn HGB, so hai KPI với LR, chọn Phóng đại, rê chuột vào điểm. Dùng Nhãn số để thấy lần.fold. Mở bảng và xem CI chứa 0 của churn. Đổi bộ lọc điểm độc lập với KPI.
2. Mở Thành phần bảo vệ, kiểm Hash-only và Raw. Mở Nhóm đặc trưng, xem G2 và G4.
3. Mở [chi phí HGB](http://127.0.0.1:4173/privacy-utility/?view=cost&model=HGB), chọn A, lần lượt thử 1 và 20. Kiểm số fold giảm.
4. Chuyển sang Rủi ro còn lại. So sánh hai metric riêng. Mở [phơi lộ số dư](http://127.0.0.1:4173/residual-risk/?view=direct), đổi Giữ nhóm và Đổi nhóm rồi chuyển sang kiểm soát 18 trường. Ở Proxy & token, đối chiếu monthly_ir và monthly_ir_decile.
5. Tab để chọn nút, Enter để kích hoạt. Bảng thay thế cho phép đọc số mà không cần hover. Escape thoát trình chiếu.

## Bảo trì

Dừng phiên do launcher tạo bằng .\Stop-Dashboard.ps1. Chỉ khi cần phát triển mới chạy .\Setup-Dashboard.ps1 để cài theo lockfile và build, cần kết nối npm lần đầu. Dùng .\Test-Dashboard.ps1 với Chrome được cài để chạy kiểm thử. Khi không có thư mục nghiên cứu, import dùng bản evidence trong ZIP. Không cần Python hoặc GPU để xem. Nếu hash sai, kiểm tra lại gói nguồn, không sửa số liệu.
