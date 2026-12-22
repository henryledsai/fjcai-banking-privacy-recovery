# Vận hành B3.4 trên Windows

Mở PowerShell trong thư mục chứa b34_run.py. Tệp đầu vào đã kiểm tra và smoke train được lưu dưới runs/extended_attribute_b3_4. Dùng đúng bốn môi trường cục bộ. Không cần quyền quản trị, cài dịch vụ hoặc Scheduled Task.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Start-Extended-B34.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Get-Extended-B34-Status.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Resume-Extended-B34.ps1
```

Start mở Python ẩn, độc lập với cửa sổ gọi. PID thực ở progress.json, khác PID launcher của venv. Tiến trình không tự khởi động khi đăng nhập lại. Windows ngủ sẽ tạm ngưng tính toán, khởi động lại hoặc đăng xuất có thể kết thúc tiến trình. Không thay đổi cấu hình nguồn. Sau gián đoạn dùng Resume khi không còn runner hoặc worker. Nếu có worker còn chạy, chờ nó kết thúc bước hiện tại. Kiểm tra nguyên nhân trước khi tiếp tục nếu có lỗi. Giữ nguyên các tệp bằng chứng.

- progress.json cập nhật nguyên tử theo khối hoặc probe. blocks trên 960, fits và test trên 144. ETA xấp xỉ theo phần công việc quan sát được với trọng số 78% khối, 19% fit, 2% test, 1% kiểm toán và báo cáo. Có thể lệch đáng kể khi backbone hoặc số vòng khác nhau. elapsed_s tính cả khoảng gián đoạn.
- execution.log ghi bước và tiến độ. error.log chứa cả cảnh báo thư viện và traceback. gpu_monitoring.csv ghi RAM và đĩa trống, VRAM, tải và nhiệt GPU khoảng 30 giây một lần khi có worker. steps.csv ghi thời gian từng tiến trình. Dùng clock.json và Get-Process để phân biệt trạng thái cũ với PID đang chạy.
- Khóa runner.lock và worker.lock do Windows quản lý, không cần xóa tệp khóa. Chỉ một tiến trình dùng GPU. Kiểm tra lại tệp đã hoàn tất trước khi tiếp tục. Các khối không có biên bản hoàn tất được tính lại. Hash sai thì dừng để điều tra. Không tự fit lại lượt có failure.json. models_locked.json đóng tập probe trước test. Không mở lại tập này bằng cách xóa khóa.
- Kiểm tra audit.json, manifest.json và complete.json trước khi coi kết quả hoàn tất. Không chạy lại khi đã có complete.json. B4 không thuộc runner.
Khi audit.json ghi partial và đã có manifest.json, Start và Resume giữ nguyên kết quả, không chạy lại các lượt thất bại. Xem failed_probes.csv và pair_coverage.csv. Trạng thái partial là kết thúc của lượt chạy hiện tại, ETA cũ không áp dụng cho phần thiếu.
