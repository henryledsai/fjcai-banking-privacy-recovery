# Phase D · Đề xuất phần mềm chạy cục bộ

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

**Đề xuất, chưa triển khai.** Ưu tiên đọc được báo cáo đã kiểm toán trên laptop Windows ngay cả khi thiếu GPU hoặc checkpoint.

## D1 · Rà soát trách nhiệm

| Mô-đun | Nguồn hiện có | Kiểm thử trước tích hợp |
|---|---|---|
| 1. Xác thực | protocol.load_data, main.load_partitions | Kiểu, tên cột, nhãn nếu đánh giá, ID, thứ tự, hash, kích thước |
| 2. Chính sách | protocol và pipeline_v2_candidate_a.INPUTS | Cột lạ không tự phát hành, chặn nhãn và hậu duệ trước tạo biến |
| 3. Token | protocol.tokenize, c3_run.token | Nhất quán, va chạm, giá trị mới, A không tạo token |
| 4. Định danh | protocol.release_features | Kiểm digest và ID vắng mặt ở đầu ra |
| 5. Nhiễu | protocol.release_features | Khớp từng trường cùng vị trí, không tái dùng seed thử nghiệm làm bí mật |
| 6. Đặc trưng | protocol, pipeline_v2_candidate_a.release | 26/20/18 theo mục đích, ngày và dẫn xuất |
| 7. Đánh giá | evaluation, c52_fit, c53_fit | Tách học và suy luận, khóa ngưỡng, xác minh model/schema |
| 8. Báo cáo | report và bảng C6 | JSON đúng schema, cùng nguồn, chỉ xuất tổng hợp |

main.run điều phối thí nghiệm có fit. Không gọi làm hàm khởi động. Một số script báo cáo chạy khi import, nên dùng bộ đọc dữ liệu độc lập. A hiện giả định vị trí chuẩn trong 80.000 dòng. Dữ liệu khác cần adapter phiên bản riêng và kiểm thử, không gán lại fingerprint benchmark.

## D2 · Kiến trúc và hợp đồng API đề nghị

Một tiến trình Python FastAPI tại 127.0.0.1, giao diện tĩnh cùng origin, SQLite lưu metadata và trạng thái công việc. Tệp C6 chỉ đọc. Thư mục công việc mới tách biệt, một worker CPU chạy lần lượt theo nhu cầu, không tải encoder lúc mở. Chọn cổng trống, kiểm origin và mã phiên ngẫu nhiên cho lệnh ghi. Không cho trình duyệt truyền đường dẫn tùy ý.

| Hoạt động | API đề xuất | Hành vi |
|---|---|---|
| Đọc | GET /v1/research, GET /v1/views/{topic} | Chỉ 13 chủ đề cho phép, kiểm hash và schema, trả phiên bản và nguồn |
| Xác thực | POST /v1/datasets/validate | Mã tài nguyên nội bộ, báo lỗi tổng hợp, giới hạn kích thước, không tự thực thi |
| Bảo vệ | POST /v1/releases | Chọn V1 hoặc A rõ ràng, kiểm chính sách, ghi ra vùng riêng, không fit |
| Suy luận | POST /v1/inference | Chỉ mô hình tin cậy có hash, tiền xử lý đi kèm, đúng schema, không chấm test lịch sử |
| Quản lý | GET /v1/jobs/{id}, POST /v1/jobs/{id}/cancel | Trạng thái chờ, chạy, hoàn tất, lỗi, hủy. Khóa chống trùng |
| Demo | GET /v1/demo | Bảng tổng hợp đã đóng băng hoặc dữ liệu giả cố định, nhãn demo rõ |
| Huấn luyện | Không có endpoint mặc định | Quy trình ngoài ứng dụng chỉ khi mở nghiên cứu và được duyệt riêng |

Dịch vụ hình ảnh trả dữ liệu tổng hợp và tên metric, đơn vị, mẫu, CI, cờ cảnh báo. Chặn so khác schema mặc định. Không dùng HTML chèn trực tiếp từ tệp. Log chỉ ghi mã công việc, thời điểm, phiên bản, hash, trạng thái, thời lượng và mã lỗi. Không ghi tên, nhãn từng dòng, token, đường dẫn nhạy cảm hoặc tham số bí mật. Từ chối tệp mô hình không tin cậy. Không tự kết nối dịch vụ ngoài.

## D3–D4 · Nghiệm thu

- Unit test bằng dữ liệu giả cho cột thiếu/trùng, sai kiểu, nhãn thiếu, ngày lỗi, RNG, projection, NaN, ngưỡng, tie, unknown category và không gọi tokenizer của A.
- Integration test từ manifest đến API và biểu đồ. So đúng 360 khóa, 180 cặp, 13 chủ đề. Mô phỏng hash sai, schema lệch, tệp thiếu, trùng yêu cầu, hết đĩa, hủy giữa chừng và khởi động lại. Trả 422 cho đầu vào sai, 409 cho xung đột phiên bản, 503 khi thiếu tài nguyên. Từ chối thay vì tự huấn luyện.
- Chạy offline trên Windows, kiểm RAM và đĩa trước việc nặng. Ghi phiên bản Python và khóa phụ thuộc, kiểm startup không gọi fit, GPU, tải model hoặc ghi runs lịch sử. Bản demo phải mở được chỉ với gói tổng hợp. Chỉ chuyển sang giao diện và báo cáo triển khai khi D được phê duyệt.
