# Kiểm toán lập luận khoa học

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

[Ma trận đầy đủ](../data/claims.csv) ghi nguồn, giao thức, metric, độ hỗ trợ, giới hạn và hai cách diễn giải cho từng ID. Các hàng Unsupported và Requires external validation là mệnh đề được kiểm tra, không được dùng như kết quả đã chứng minh.

| claim_id | claim | support | allowed | avoid |
|---|---|---|---|---|
| K01 | Tái dựng khớp 47/122 ô | Supported within scope | Tái dựng một phần | Mã gốc đã được phục hồi |
| K02 | Full V1 thay đổi rất ít AUC địa lý của LR và HGB | Supported within scope | Mức thay đổi quan sát nhỏ | Chứng minh tương đương |
| K03 | B4 đủ 360 khóa và 180 cặp | Supported within scope | Đủ ma trận công bố nội bộ | 360 lần huấn luyện encoder |
| K04 | Thứ hạng pooling phụ thuộc nhiệm vụ và encoder | Exploratory | Chênh lệch mô tả | Pooling tốt nhất toàn cục |
| K05 | Token tên giữ liên hệ với nhãn giới trên khóa khớp | Supported within scope | Rủi ro khi phát token | Tái định danh người thật |
| K06 | G2 đóng góp phần lớn mức giảm địa lý của A | Exploratory | Động cơ thiết kế | Hiệu quả nhân quả của từng cột |
| K07 | Địa lý giảm ở 30/30 cặp ngoài | Supported within scope | Giảm nhất quán trong thiết kế | Chặn được mọi đối thủ |
| K08 | A giữ thứ hạng churn gần V1 | Partially supported | Hiệu trung bình nhỏ | Nghiệp vụ tương đương |
| K09 | Ngưỡng thay đổi số FP và FN | Supported within scope | Đếm thay đổi cùng dòng | AUC bằng nhau nên quyết định giống nhau |
| K10 | Chi phí phụ thuộc tỷ lệ FN/FP | Exploratory | Độ nhạy kịch bản | Lợi nhuận ngân hàng |
| K11 | A giữ nhóm số dư khoảng 99,746% | Supported within scope | Phơi lộ trực tiếp cao | Xác định số dư chính xác |
| K12 | Khi ẩn nguồn, nhóm số dư vẫn suy ra được | Supported within scope | Phân nhóm có tín hiệu mạnh | Khôi phục số dư liên tục |
| K13 | Giới gần mốc ngẫu nhiên | Partially supported | Chưa có bằng chứng xếp hạng ổn định | Dữ liệu an toàn |
| K14 | Tuổi và nghề còn tín hiệu | Supported within scope | So với baseline từng đích | Xếp hạng chéo metric |
| K15 | Dự đoán hôn nhân tập trung mã 1 | Supported within scope | Xem từng lớp | Suy diễn ý nghĩa xã hội |
| K16 | monthly_ir có liên hệ với nhóm số dư | Exploratory | Liên hệ thống kê | Nguồn sinh tất định |
| K17 | A làm tăng rủi ro số dư so với B4 | Unsupported | Chỉ mô tả hai mức | Kết luận tăng do V2 |
| K18 | Nhiễu 1% bảo đảm DP | Unsupported | Nêu tham số nhiễu | Bảo đảm riêng tư tuyệt đối |
| K19 | Có thể dùng cho khách hàng thật | Requires external validation | Cần nguồn và đánh giá ngoài | Sẵn sàng triển khai |
| K20 | Churn dự báo hành vi tương lai | Requires external validation | Phân loại hồi cứu | Dự báo tương lai đã xác minh |
| K21 | Đóng góp mới trên toàn thế giới | Unsupported | Mở rộng so với bản thảo | Tính mới toàn cầu |

## Cảnh báo cần giữ trong luận văn

- Bản thảo và bản tái dựng khác dấu hiệu thống kê ở LR 42. 47 ô khớp không phải tỷ lệ chính xác của mô hình. Giữ cả hai nguồn trong bảng, không thay số bài báo bằng số tái dựng.
- Đối chiếu điểm và CI của C5.3 với dung sai 10⁻¹² phát hiện bảy trường hợp điểm nằm ngoài khoảng. Sáu ECE là thống kê phi tuyến dùng trị tuyệt đối, một Spearman gần biên 1. Khoảng percentile có thể lệch khỏi điểm gốc. Đây là cờ thận trọng về khoảng phụ, chưa xác nhận lỗi tính toán. Không tự sửa CI, không dùng để suy luận về độ chính xác hiệu chuẩn hoặc tương quan. Không có cảnh báo này cho AUC, Macro F1 chính hoặc tỷ lệ giữ nhóm.

| task | method | metric | mean | lo | hi |
|---|---|---|---|---|---|
| balance | LR | ece | 0.011952769 | 0.013551561 | 0.016830015 |
| balance | HGB | ece | 0.017139843 | 0.017324756 | 0.021215217 |
| balance | prior | ece | 0.003226855 | 0.003580879 | 0.007694543 |
| age | HGB | ece | 0.013532282 | 0.014761757 | 0.019574881 |
| age | prior | ece | 0.003543851 | 0.003624938 | 0.007836721 |
| geography | prior | ece | 0.000000000 | 0.002673922 | 0.006499864 |
| direct | A | spearman | 0.999956046 | 0.999953068 | 0.999954904 |

- Điểm cao nhất của một bảng có thể chịu thiên lệch chọn cực trị. Đọc cùng các kết quả còn lại, chi phí tính toán và thiết kế. Không tuyên bố mô hình tối ưu hay tính mới toàn cầu.
