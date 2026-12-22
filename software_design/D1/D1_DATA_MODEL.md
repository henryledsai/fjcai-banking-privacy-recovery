# Mô hình dữ liệu và vòng đời

## Ba miền

1. Snapshot C6 chỉ đọc. Khóa nội bộ (version, topic, section, ordinal) ổn định trong đúng manifest. Đối chiếu nghiệp vụ theo D1_RESEARCH_ARTIFACT_INTEGRATION. Không flatten registry vào bảng demo. Mảng và kiểu nullable giữ nguyên cho đến projection.
2. Fixture tổng hợp xác thực ở worker. Chỉ chấp nhận demo-prefix-v1, không nhận bản ghi từ client. Nhãn và khóa chỉ dùng nội bộ để xác thực và loại bỏ. Tối đa 10 dòng. Mỗi hàng hiển thị bằng thứ tự trong bảng tạm, không dùng index nguồn. Không lưu token, mapping, ID, giá trị dòng hay dự đoán vào DB.
3. SQLite đề xuất tại var/demo/history.sqlite3. Bật foreign_keys mỗi kết nối. Dùng UTC ISO 8601, duration_ms nguyên không âm. schema_version qua PRAGMA user_version. Migration chỉ vùng demo trong transaction, sai phiên bản khóa ghi.

| Bảng | Cột và ràng buộc |
|---|---|
| session | sid TEXT PK nội bộ, created_utc TEXT, expires_utc TEXT. Bí mật phiên chỉ trong RAM |
| job | jid TEXT PK ngẫu nhiên, sid FK session ON DELETE CASCADE, idem TEXT, policy TEXT CHECK v1/v2/both, fixture TEXT, seed INTEGER CHECK 42/43/44, row_count INTEGER 1..10, adapter_version TEXT, state TEXT, created_utc TEXT, ended_utc TEXT nullable, error_code TEXT nullable, UNIQUE(sid,idem) |
| stage | jid FK job CASCADE, branch TEXT v1/v2, position INTEGER 1..8, status TEXT, reason_code TEXT nullable, PK(jid,branch,position) |
| event | jid FK job CASCADE, seq INTEGER, at_utc TEXT, state TEXT, PK(jid,seq) |

PK và FK ứng dụng không xuất dưới dạng ID nghiên cứu. jobHandle ngẫu nhiên chỉ dùng trong phiên. Một session có nhiều job, mỗi job có tối đa 16 stage và chuỗi event. Index (sid,created_utc), (state,created_utc). D2 chuẩn bị migration, D3 dùng bảng. Lịch sử chỉ metadata theo phiên, hết phiên xóa, quét mục quá 24 giờ khi mở. Bộ nhớ kết quả đã che TTL 10 phút. Nếu hết hạn trả 410, không chạy lại.

~~~mermaid
stateDiagram-v2
 [*] --> queued
 queued --> running
 queued --> cancelled
 running --> succeeded
 running --> cancelled
 running --> failed
 running --> interrupted
 queued --> interrupted
~~~

Ghi event và chuyển trạng thái bằng UPDATE có điều kiện trạng thái cũ trong cùng transaction. Chỉ công bố kết quả khi commit succeeded. Khi restart đánh dấu queued/running là interrupted trước dọn phiên. Không retry tự động. Khóa trùng cùng payload trả job hiện có, khác payload trả 409.

## Ngữ nghĩa kết quả

Mỗi envelope mang source, version, scope, warnings. Một nguồn cho mỗi envelope, ghép nhiều panel giữ nhãn riêng. Precomputed research có topic, section và phase theo dữ liệu. Live execution có adapter_version và tham số được phép. Illustrative example dành cho bảng mẫu tĩnh khi không có fixture. Không thay thế giá trị thiếu bằng 0. Lưu tỷ lệ 0..1 trong JSON, nhân 100 đúng một lần ở UI. Hiệu có dấu không ép về 0..1. Giá trị break_even dạng chuỗi giữ nguyên. Chỉ lưu số tổng hợp, không tạo kho dự đoán.
