# Mô hình đe dọa và kiểm soát

Phạm vi là máy cá nhân trình diễn dữ liệu tổng hợp. Tin cậy tài khoản Windows và bộ cài đã kiểm chứng. Không bảo vệ trước quản trị viên máy bị chiếm quyền, quay màn hình hay mã độc cùng quyền. Không nhận dữ liệu ngân hàng thật, không cam kết DP, ẩn danh hoặc đạt chuẩn sản xuất.

| Rủi ro | Kiểm soát | Kiểm thử nghiệm thu |
|---|---|---|
| Trang khác điều khiển localhost | Chỉ bind 127.0.0.1, cổng ngẫu nhiên, Host đúng IP:cổng, không proxy header hay CORS. Origin chính xác cho ghi, chặn cross-site | Host lạ, Origin null, CSRF thiếu đều 403 |
| Lộ phiên | Launcher mở trang tĩnh với nonce dùng một lần ở fragment, JS xóa fragment ngay và đổi qua POST /session nội bộ. Cookie HttpOnly SameSite=Strict host-only theo phiên, CSRF lưu RAM, hết hạn sau 30 phút nhàn rỗi. Không ghi URL | Replay nonce thất bại, job phiên khác 404, đóng app hủy phiên |
| Dữ liệu ra ngoài | Không CDN, telemetry, font mạng, fetch_data hoặc URL tùy ý. CSP default-src self, connect-src self, object-src none, frame-ancestors none, script dùng hash build. no-store, no-referrer, không nhúng HTML nguồn | Chặn mạng ngoài và kiểm network log, inject chuỗi HTML phải hiện như text |
| Đọc/ghi sai vùng | Allowlist topic → tên cố định, canonical root, chặn absolute/UNC, traversal, ADS, symlink/junction/reparse. Tài khoản chạy chỉ đọc bản sao nghiên cứu, không đổi ACL kho gốc. Mở đọc một lần, hash và parse cùng buffer | Fixture thiếu/sai hash/lệch schema trả 503, đối chiếu trước sau không phát sinh ghi |
| Lộ PII, mapping hoặc fingerprint | Không upload, chỉ fixture định sẵn. DTO allowlist cả nested, bỏ index, ID, digest, token, category định danh và đường dẫn. Tắt access log thô và body lỗi validation | Canary trong fixture, exception, JSON lồng và query không xuất trong response/log/SQLite |
| Model không tin cậy | Không unpickle/joblib.load trong app, không tự tải, huấn luyện hay chạy Transformer. Hash không thay thế nguồn tin cậy | App hoạt động khi không có checkpoint, kiểm spy chặn load/fit/predict |
| Cạn tài nguyên hoặc ghi đè | Hạn mức request, queue, timeout, job riêng, transaction và hủy có điều kiện. Kiểm đĩa trống trước job | Gửi trùng, hủy sát commit, restart, hết đĩa và RAM thấp không tạo kết quả giả |

Nhật ký chỉ gồm UTC, tên route mẫu, trạng thái, mã lỗi định sẵn, thời lượng, phiên bản. Không log query, header, cookie, seed kèm bản ghi, thông tin máy, nội dung hoặc traceback. Xoay hai tệp tối đa 1 MiB mỗi tệp, dọn sau 24 giờ. Khi nghi ngờ rò rỉ, tắt live, thu hồi phiên, giữ mã sự kiện tối thiểu, xác minh lại gói tin cậy. Không tự sửa kho khóa.

## Token trong nghiên cứu

16 byte do NumPy RNG có seed tái lập, giữ quan hệ bằng nhau và có thể lộ tần suất. SHA-256 có tiền tố cột không có bí mật riêng, digest bị loại khỏi learner. Nhiễu nhân 1% không cung cấp ngân sách riêng tư. Không trình bày ba thao tác như bảo đảm an toàn. Nếu định triển khai thật cần đánh giá độc lập, phân quyền, quản lý khóa, ngẫu nhiên mật mã, vault tách biệt, chính sách xoay/hủy, kiểm toán truy cập và kiểm soát liên kết. Không thay cơ chế trong kết quả khóa.
