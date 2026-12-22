# Đề xuất D2 · chờ phê duyệt

**Chưa triển khai.** Quyết định cần duyệt sau D1 là cho phép tạo backend riêng, môi trường riêng và khóa phụ thuộc phục vụ nền tảng đọc. Không dùng việc duyệt D1 để chạy D2. Không mở nghiên cứu.

## Phạm vi 4–6 ngày công

1. Nửa đến một ngày. Chụp danh mục hash gốc, tạo vùng app, quality và var/demo độc lập. Chọn runtime Windows riêng, khóa FastAPI, Uvicorn, Pydantic, validator và Pytest. Không sửa .venv hoặc requirements nghiên cứu.
2. Một đến hai ngày. Xây FileRegistry nhận duy nhất root tin cậy, kiểm digest manifest, giới hạn kích thước bằng danh mục đóng gói, parse chặt, kiểm schema Draft 2020-12 và khóa chéo. Projection đóng, snapshot nguyên tử. Không mount runs.
3. Một ngày. Tạo launcher loopback, phiên một lần, DTO lỗi và log lọc. Route /health, /session, /system, /overview, /dataset/metadata, /pipeline/architecture và /reports. OpenAPI cho phần này. Chưa có fixture preview, job hay route evaluation D4.
4. Nửa ngày. SQLite migration đầu, kiểm foreign key và quyền thư mục. Lỗi DB không làm mất đọc snapshot, liveReady=false trong D2.
5. Một ngày. Contract test và báo cáo Windows offline. Đóng gói diff, lockfile, kết quả kiểm thử, các giới hạn và đề nghị D3.

## Bộ kiểm chấp nhận

| Tình huống | Kỳ vọng |
|---|---|
| 13 cặp đúng, không model hay mạng | Startup thành công, trả nguồn và phiên bản chính xác, không import script nghiên cứu |
| Sửa một byte ở bản sao thử, thiếu schema, topic lạ hoặc trùng khóa | degraded, 503 cho dữ liệu, không tự tải, không ghi kho |
| Sai enum, null ngoài schema, NaN, thừa thuộc tính | Bị chặn dù manifest fixture đã cập nhật |
| 360 khóa và 180 cặp, 4 hàng ablation, 954 registry, 7 cờ | Đúng số và lineage, dùng test nội bộ cho view chưa mở API |
| Header phiên bản khác, filter rác, Host lạ, nonce replay | 409, 422, 403, 403 tương ứng, không lộ giá trị |
| Kiểm DTO lồng và log với canary | Không ID, token, digest, đường dẫn và dữ liệu dòng |
| SQLite read-only hoặc hết đĩa, mở lại | Báo degraded phù hợp, vẫn tra cứu khi snapshot hợp lệ |
| Đối chiếu trước và sau | Không đổi nguồn hay kết quả, không fit, Transformer, tải checkpoint hoặc tạo split |

Dừng nếu hash thật lệch hoặc phát hiện lỗi khoa học xác nhận được. Lập biên bản riêng, giữ nguyên bản khóa. Rollback bằng dừng launcher và quay lại gói phần mềm trước đó, không khôi phục đè lên C6. Nghiệm thu bằng log kiểm thử đã lọc và bản OpenAPI sinh từ backend, sau đó trình duyệt D3.
