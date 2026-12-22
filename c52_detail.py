from c52_reports import *
report('STATISTICAL_AUDIT','C5.2 · Kiểm toán thống kê và tái lập',f"""
## Khóa trước khi fit

Khóa UTC {js(lk)['utc']}, bắt đầu đầu tiên {cv.start.min()}. SHA-256 của [khóa JSON](../protocol/locked_protocol.json) là {sha(lk)}. Khóa gồm mã chia, điều phối fit, tham số, schema và kế hoạch phân tích. Mã tổng hợp và vẽ được hoàn thiện sau khóa, lưu hash riêng khi bàn giao. Không sửa ngưỡng hoặc cấu hình dựa trên điểm ngoài.

Kiểm tra 80.000 vị trí mỗi seed, SHA nguồn, kích thước và đủ bốn tầng trước fit. [Sổ phân hoạch](../audit/splits.csv) ghi SHA từng NPZ và số dòng mỗi tầng theo 2×địa lý + churn. Hợp train, validation trong, đánh giá ngoài của từng fold bằng đúng 41.010 dòng. Mỗi dòng đánh giá ngoài một lần mỗi lần lặp. Không có địa chỉ lạ. Đã thử dữ liệu giả có tên mới, thay nhãn và ID, kiểm tra trường cấm, cấm gọi token trong A, kiểm nhiễu độc lập theo trường và khớp phép chiếu chính xác. Ánh xạ tên mới chỉ có nghĩa trong phần áp dụng tương ứng.

LR chạy {cv[cv.model=='LR'].iterations.min()}–{cv[cv.model=='LR'].iterations.max()} vòng, không có cảnh báo hội tụ. HGB đủ 150 vòng theo thiết kế. 120 bộ tham số đã fit có hash tệp riêng biệt. Đã kiểm cột, số mẫu chuẩn hóa, trung vị, danh mục train và [tái tạo xác suất](../audit/replay.csv) chính xác cho 240 phần đánh giá. Xác minh SHA từng mô hình, ngưỡng và xác suất cùng thứ tự dòng, nhãn, thời điểm khóa trước dự đoán ngoài.

## Ước lượng chính

{tab(ci.drop(columns=['metric','policy','ratio']))}

Tính riêng AUC trong mỗi fold, trung bình đều năm fold rồi ba lần. Kiểm tra chéo ROC-AUC bằng tổng hạng trung bình khi hòa điểm, AP và PR-AUC bằng sắp xếp giảm dần và gom điểm bằng nhau, ma trận lỗi bằng mặt nạ, loss bằng công thức trực tiếp, ECE bằng khoảng xác suất và chỉ số phân loại bằng sklearn. Ngưỡng đối chiếu bằng tổng tích lũy theo nhóm điểm, gồm 0,5. Sai số tuyệt đối cho phép 10⁻¹². Kiểm tra thay đổi FP/FN bằng hai đường tính và chi phí theo số đếm so với chuẩn hóa.

## Bất định có điều kiện

Với mỗi mẫu b, lấy có hoàn lại 41.010 vị trí trong tập hợp lệ, dùng duy nhất vector đếm w cho toàn bộ 120 nhánh. Tại mỗi mức điểm tăng dần, nhân khối lượng dương với khối lượng âm bên dưới cộng nửa khối lượng âm bằng điểm. Chia tổng cho tích hai khối lượng lớp cùng fold. Tính hiệu ghép cặp từ hai phía trên cùng mẫu. Với chi phí, cộng lỗi có trọng số qua năm fold và chia tổng trọng số của lần lặp trước khi lấy trung bình và nhân 1.000.

2.000/2.000 hợp lệ, không mất lớp, không thay mẫu. Nếu mất lớp sẽ ghi lỗi và ngừng xuất CI liên quan. Đối chiếu mẫu trọng số 1 cùng các lượt 1, 1.000, 2.000 bằng cách lặp tường minh chỉ mục và dùng sklearn cho AUC, đếm lại lỗi theo hai ngưỡng. Kiểm tra phân vị bằng nội suy trực tiếp trên dãy đã sắp. Đối chiếu 4 bộ AUC và 20 kịch bản chi phí với [bảng CI](../data/bootstrap_intervals.csv).

CI percentile 95% biên, không điều chỉnh đa so sánh. Không diễn giải thành khoảng đồng thời, p-value hoặc bằng chứng tương đương. Mẫu bootstrap giữ nguyên mô hình, fold và ngưỡng nên không bao gồm bất định fit lại, chọn ứng viên và biến động nguồn. Các fold có train giao nhau, ba lần dùng chung dòng. SD mẫu không phải sai số chuẩn.
""")
report('LIMITATIONS','C5.2 · Phạm vi suy luận',"""
1. **Dữ liệu đã dùng.** 17.427 dòng luôn ở train cũ và 23.583 dòng từng làm validation cũ. Đổi seed và loại toàn bộ test cũ không xóa tiếp xúc khi thiết kế A. Tập con có thể khác phân bố C4. Không lấy chênh lệch mức AUC giữa hai giai đoạn làm hiệu quả can thiệp.
2. **Đơn vị lấy mẫu.** ID dòng duy nhất chưa xác minh tính độc lập khách hàng. Bootstrap ghép theo dòng có thể đánh giá thấp bất định nếu tồn tại cụm. Mỗi lần lặp đổi cả chia tập lẫn RNG bảo vệ và mô hình. Không tách riêng được các nguồn biến động này.
3. **Đe dọa hữu hạn.** Chỉ xét TP.HCM so với còn lại với LR/HGB. Không suy rộng tới thuộc tính khác, đối thủ có nguồn phụ, liên kết hoặc bảo đảm ẩn danh. V1 giữ cấu trúc lặp của token. A loại hai khóa trực tiếp nhưng còn trường nhóm, ngày và tài chính. Bỏ sáu trường đồng thời không nhận diện hiệu riêng từng trường.
4. **Thời gian.** Thiếu thời điểm exit, mốc quan sát và công thức sinh biến. last_active_date, last_transaction_month và trạng thái hoạt động có thể chứa dấu hiệu sau biến cố. Churn chỉ là phân loại hồi cứu. Chưa loại trừ phụ thuộc ẩn ở sáu trường chưa rõ nguồn.
5. **Ứng dụng.** Chi phí giả định và ngưỡng BA không mô phỏng đủ lợi ích giữ chân, ngân sách và tác động liên hệ. CI giữ fit cố định. Chưa có biên tương đương, chưa có dữ liệu ngoài để xác nhận độc lập. Cần nguồn mới, kiểm tra trùng khách hàng, khóa mốc thời gian, mục tiêu và tiêu chuẩn chấp nhận trước khi đánh giá triển khai.
""")
report('C5_3_RESIDUAL_PRIVACY_EXECUTION_PROPOSAL','C5.3 · Đề xuất đo rủi ro còn lại',"""
**Chờ phê duyệt riêng. Chưa triển khai.** Mục tiêu là đo thông tin còn suy ra từ bản phát hành A. Dùng địa lý C5.2 làm mốc, không fit lại. Giữ nguyên tám mô-đun và tách đo phơi lộ trực tiếp khỏi suy luận khi nguồn đã ẩn.

| Nhánh | Đầu vào | Đích và chỉ số | Fit dự kiến |
|---|---|---|---|
| Gender | A 20 | female theo B2, ROC-AUC và AP | 30 |
| Age Group | A 20 | ≥ 50, ROC-AUC và AP | 30 |
| Encoded Marital Status | A 20 | bốn mã danh nghĩa, Macro F1 và recall từng lớp | 30 |
| Occupation | A 20 | mười lớp NFC, Macro F1 và F1 từng lớp | 30 |
| Balance Group ẩn | 18 | ≥ trung vị Raw train, ROC-AUC và AP | 30 |
| Balance phát hành | A 20 | đổi nhóm, sai lệch và độ nhạy gần trung vị | 0 |

## Trình tự đề nghị

1. Kiểm hash C5.2 và nguồn, khóa định nghĩa lớp, ngưỡng, số lượt, seed và phần mềm. Dùng lại 15 phân hoạch chung sau kiểm đủ lớp. Không thêm test cũ. Dừng nếu thiếu lớp hoặc cần phân tầng khác, trình lại phương án riêng.
2. Xác minh lineage của customer_segment, engagement_score, loyalty_level, digital_behavior, risk_segment và cluster_group. Kiểm proxy tất định, độ phủ, tần suất hiếm và thời điểm có sẵn trên train và validation trong. Tên và địa chỉ không được phát hành. Không tra danh tính. Dừng khi có đường phụ thuộc trực tiếp chưa loại trừ, nhất là monthly_ir với số dư.
3. Tạo nhãn trước, loại nguồn và hậu duệ trước tạo đặc trưng. Với nhánh 18 trường chặn cả balance và balance_income_ratio, kiểm bất biến khi thay nguồn, đối chiếu hình chiếu và vị trí RNG. Không ghép churn 20 cột với rủi ro 18 cột. Muốn tính đánh đổi cùng schema cần duyệt thêm 30 fit churn.
4. Đo riêng 15 fold phơi lộ trực tiếp bằng trung vị Raw train, tỷ lệ giữ nhóm, chuyển hai hướng, phân vị 50/90/95 sai lệch tuyệt đối, tỷ lệ số dư 0 và sai lệch tương đối khi khác 0. Khoảng cách tới trung vị phân nhóm theo train.
5. Đề xuất 150 fit CPU mới theo LR/HGB, train riêng mỗi nhánh, ngưỡng BA cho nhị phân, argmax cho đa lớp. So prior train, majority và ngẫu nhiên theo prior với seed khóa trước. Đánh giá ngoài sau khóa, báo phân bố dự đoán và từng lớp, không gộp AUC với Macro F1. Bootstrap chung theo dòng nếu đủ lớp. Dự toán lại tài nguyên đa lớp trước fit, dừng khi thiếu lớp, lỗi hội tụ hoặc sai SHA. Chỉ xuất báo cáo tổng hợp và kiểm toán. Đây vẫn là nghiên cứu nội bộ.
""")
