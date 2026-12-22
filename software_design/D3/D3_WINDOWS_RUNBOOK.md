# Mở BankPrivacy Lab D3

Chạy từ thư mục dashboard của dự án hoặc bản ZIP đã giải nén. Cần node.exe trong PATH. Bản dựng out có sẵn, không cần cài dependency để xem.

~~~powershell
.\Start-Dashboard.ps1
~~~

Nếu đã có phiên chạy trên cổng mặc định, mở http://127.0.0.1:4173/ và nhấn Ctrl+F5. Dùng /pipeline/ hoặc /benchmark/ để đi thẳng vào trang mới. Nếu chạy cổng riêng xem url trong .server.json.

~~~powershell
.\Stop-Dashboard.ps1
~~~

Nếu cổng bận, chọn .\Start-Dashboard.ps1 -Port 4180. Nếu máy chặn script tải về, chạy node scripts/serve.mjs trong dashboard, mở http://127.0.0.1:4173/ và Ctrl+C để dừng. Không mở HTML trực tiếp qua file://. Không phục vụ thư mục evidence hay gốc dự án.

## Trình chiếu

1. Tổng quan, mở trạng thái nghiên cứu và rê vào các cặp điểm. Chuyển sang trục 0–1, thử legend và bật Trình chiếu. Escape để thoát.
2. Pipeline, chọn so sánh, xem token, băm, nhiễu và dẫn xuất. Mở Ma trận trường, tìm balance để kiểm nhánh chặn nguồn.
3. Benchmark, chọn Balance Group rồi Occupation. Kiểm chuyển metric, seed, Bootstrap CI, heatmap, bảng và xuất CSV. Sao chép URL để mở lại bộ lọc chính.

Dừng server trước khi build. Setup-Dashboard.ps1 cài theo lockfile và build, cần mạng lần đầu. Start-Dashboard.ps1 -Mode Development chạy Next dev. Build-Dashboard.ps1 tạo lại out. Test-Dashboard.ps1 kiểm dữ liệu, TypeScript, ESLint, Vitest, build và Chrome. Không cần Python, GPU hoặc backend.
