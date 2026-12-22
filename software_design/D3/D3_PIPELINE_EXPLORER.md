# Pipeline Explorer · /pipeline/

Chọn V1 Full, V2 Candidate A hoặc chế độ so sánh. Bấm vào một trong tám bước. Panel trình bày mục đích, đầu vào, đầu ra, chính sách, trường, thuật toán, hạn chế và hàm minh chứng. Trên điện thoại panel nằm dưới danh sách. Các nhãn mô tả trách nhiệm trong nghiên cứu, không báo tiến độ thực thi.

| Bước | V1 Full | Candidate A |
|---|---|---|
| Kiểm tra dữ liệu | Xác minh CSV và hash | Giữ trách nhiệm, yêu cầu vị trí gốc |
| PII | Loại nhãn, xử lý theo tên trường | Chỉ nhận 17 nguồn |
| Token hóa | 16 byte theo giá trị trong từng trường | Bỏ qua vì không còn tên và địa chỉ |
| Định danh | Băm nếu còn khóa, loại khóa trước learner | Loại đầu vào từ chính sách, không tạo digest |
| Nhiễu | Nhân Gaussian trên bốn trường | Giữ luồng chuẩn theo vị trí và trường |
| Đặc trưng | 26 trường Full | 20 trường A, thay đổi schema |
| Đánh giá | Điều kiện và đích theo benchmark | Phân biệt C4, C5.2 và C5.3 |
| Báo cáo | Tổng hợp theo giao thức | Giữ nguồn và phân biệt điểm dùng lại |

Active là áp dụng. Modified là thay đổi chính sách, schema hoặc giao thức dù trách nhiệm vẫn giữ. Skipped là thao tác không gọi. Excluded là loại đầu vào. Không ánh xạ một bước thành một hàm giả.

## Kiểm tra công thức

Đối chiếu protocol.tokenize, protocol.release_features, pipeline_v2_candidate_a.release và c53_base.views. Nhiễu nhân x(1+ε), ε có trung bình 0 và SD 0,01. Hai ngày sang số ngày từ epoch. Ba dẫn xuất là balance/(monthly_ir+1), 0,4 engagement_score + 0,4 credit_sco + 0,2 tenure_ye và risk_score/(credit_sco+1). Token nhất quán giữ quan hệ bằng nhau. Không tách được tác dụng riêng của SHA-256 khi learner không nhận khóa. Không có bảo đảm DP.

Ma trận dùng release và controlled trong modular_pipeline_architecture. Có 31 dòng danh mục, 26 trường Full, 20 A, 17 nguồn A, ba dẫn xuất và sáu trường chưa rõ nguồn. Controlled Balance dựng riêng từ 16 nguồn và hai dẫn xuất, chặn balance trước khi tạo biến. Tìm theo tên không phân biệt hoa thường, kết hợp bộ lọc. Bảng không chứa giá trị khách hàng. Tham chiếu thêm D1_MODULAR_PIPELINE_AUDIT và C6_PIPELINE_V2_SYNTHESIS.
